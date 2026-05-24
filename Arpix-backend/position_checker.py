"""
Position checker — answers one simple question:
"Is a person visible and roughly centred in the frame?"

No scoring, no joint feedback. Just: ready to capture or not.
Uses MediaPipe Tasks PoseLandmarker (Lite model) for speed.
"""

import os
import urllib.request
from PIL import Image
import numpy as np


# ── Model download helper ────────────────────────────────────────────────────

_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "pose_landmarker/pose_landmarker_lite/"
    "float16/latest/pose_landmarker_lite.task"
)
_MODEL_PATH = os.path.join(os.path.dirname(__file__), "pose_landmarker_lite.task")


def _ensure_model():
    """Download the Lite .task model if it isn't cached locally."""
    if not os.path.exists(_MODEL_PATH):
        print(f"[INFO] Downloading pose_landmarker_lite.task …")
        urllib.request.urlretrieve(_MODEL_URL, _MODEL_PATH)
        print(f"[INFO] Download complete → {_MODEL_PATH}")


class PositionChecker:
    def __init__(self):
        self._landmarker = None  # lazy init

    def _load(self):
        if self._landmarker is None:
            try:
                import mediapipe as mp

                _ensure_model()

                BaseOptions   = mp.tasks.BaseOptions
                PoseLandmarker = mp.tasks.vision.PoseLandmarker
                PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions
                VisionRunningMode = mp.tasks.vision.RunningMode

                options = PoseLandmarkerOptions(
                    base_options=BaseOptions(model_asset_path=_MODEL_PATH),
                    running_mode=VisionRunningMode.IMAGE,
                    num_poses=1,
                    min_pose_detection_confidence=0.4,
                    min_tracking_confidence=0.4,
                )
                self._landmarker = PoseLandmarker.create_from_options(options)
                self._mp = mp  # keep ref for mp.Image
                print("[INFO] MediaPipe PoseLandmarker (Tasks API) loaded")
            except Exception as e:
                print(f"[WARNING] MediaPipe unavailable: {e}")
                self._landmarker = "fallback"

    def check(self, img: Image.Image, pose_id: str = "") -> dict:
        """
        Returns:
          person_detected: bool
          is_in_position:  bool  (person visible + roughly centred)
          hint:            str   (shown to user on screen)
        """
        self._load()

        if self._landmarker == "fallback":
            return {
                "person_detected": False,
                "is_in_position": False,
                "hint": "Server pose check unavailable — use manual capture",
            }

        frame = np.array(img)

        # Convert to MediaPipe Image
        mp_image = self._mp.Image(
            image_format=self._mp.ImageFormat.SRGB,
            data=frame,
        )

        try:
            results = self._landmarker.detect(mp_image)
        except Exception:
            return {
                "person_detected": False,
                "is_in_position": False,
                "hint": "Processing error — try again",
            }

        if not results.pose_landmarks or len(results.pose_landmarks) == 0:
            return {
                "person_detected": False,
                "is_in_position": False,
                "hint": "Step back so your full body is visible",
            }

        # First detected pose
        lm = results.pose_landmarks[0]

        # ── Visibility check ──────────────────────────────────────────────
        # Key landmarks: shoulders (11,12), hips (23,24)
        key_vis = [lm[i].visibility for i in [11, 12, 23, 24]]
        if any(v < 0.4 for v in key_vis):
            return {
                "person_detected": True,
                "is_in_position": False,
                "hint": "Step back — full body not visible",
            }

        # ── Centre check ──────────────────────────────────────────────────
        hip_x = (lm[23].x + lm[24].x) / 2.0
        hip_y = (lm[23].y + lm[24].y) / 2.0

        off_x = hip_x < 0.25 or hip_x > 0.75
        off_y = hip_y < 0.15 or hip_y > 0.85

        if off_x:
            direction = "left" if hip_x > 0.75 else "right"
            return {
                "person_detected": True,
                "is_in_position": False,
                "hint": f"Move a bit to the {direction}",
            }

        if off_y:
            return {
                "person_detected": True,
                "is_in_position": False,
                "hint": "Step back a little more",
            }

        # ── Full body visible check ───────────────────────────────────────
        ankle_vis = [lm[i].visibility for i in [27, 28]]
        if all(v < 0.3 for v in ankle_vis):
            return {
                "person_detected": True,
                "is_in_position": False,
                "hint": "Step back so full body fits in frame",
            }

        return {
            "person_detected": True,
            "is_in_position": True,
            "hint": "Hold still! 📸",
        }

    def close(self):
        if self._landmarker and self._landmarker != "fallback":
            self._landmarker.close()
