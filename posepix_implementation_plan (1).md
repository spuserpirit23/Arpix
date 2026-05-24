# PosePix – AI Travel Photo Pose Suggester

A Flutter mobile app for travelers and photography lovers. Point your camera at a location (bench, wall, stairs, bridge, nature…), the app detects the scene and shows a semi-transparent ghost pose overlay on the live camera feed. Position yourself to match the ghost, and the app auto-captures the shot.

**No real-time feedback. No fitness tracking. Just beautiful travel photos.**

---

## Core User Flow

```
Open app
  → Point camera at scene (bench, wall, stairs, bridge…)
  → App auto-detects scene  OR  user manually picks from list
  → App shows 3–5 pose suggestions for that scene (solo + couple)
  → User picks a pose → semi-transparent ghost overlay appears on camera
  → User positions themselves to match the ghost
  → App auto-captures when user is roughly in position
  → Save / Share the photo
```

---

## What Changed From Previous Plan

| Area | Old Plan (pose matching) | New Plan (pose suggester) |
|---|---|---|
| Purpose | Match yoga/fitness poses | Look great in travel photos |
| Scene detection | None | YOLOv8 object detection |
| Ghost overlay | Skeleton wireframe | Illustrated human silhouette |
| Feedback | Real-time joint scoring | None – just show the ghost |
| Pose library | 6 generic poses | 50+ poses organized by scene |
| Target user | Fitness enthusiast | Traveler / photography lover |
| Auto-capture | Score threshold | Rough position match |

---

## Tech Stack

### Flutter (Mobile Client)

| Package | Purpose |
|---|---|
| `camera` (^0.10.5) | Live camera preview & capture |
| `http` (^1.2.0) | API calls to Python backend |
| `image` (^4.1.7) | Frame compression before sending |
| `permission_handler` (^11.3.1) | Camera + storage permissions |
| `path_provider` (^2.1.3) | Save captured photos |
| `share_plus` (^9.0.0) | Share photos |
| `device_info_plus` (^10.1.0) | Device capability detection |
| `cached_network_image` (^3.3.1) | Cache pose reference images |

### Python Backend (Server)

| Package | Purpose |
|---|---|
| `fastapi` | REST API framework |
| `uvicorn` | ASGI server |
| `ultralytics` | YOLOv8 scene/object detection |
| `mediapipe` | Human pose landmarks for ghost generation |
| `pillow` | Image processing |
| `numpy` | Coordinate math |
| `python-multipart` | Accept image uploads |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  Flutter App                                                │
│                                                             │
│  Camera preview (live)                                      │
│    → Every 1s: send frame to /detect-scene                  │
│    → Receive: scene_type ("bench", "wall", "stairs"…)       │
│                                                             │
│  User picks pose suggestion                                 │
│    → Load ghost overlay (SVG silhouette / PNG)              │
│    → Draw semi-transparent on top of camera                 │
│                                                             │
│  User positions themselves                                  │
│    → Every 500ms: send frame to /check-position             │
│    → Receive: is_in_position (bool)                         │
│    → Auto-capture when true                                 │
│                                                             │
└─────────────────────────────────────────────────────────────┘
                         │
┌─────────────────────────────────────────────────────────────┐
│  Python Server (FastAPI)                                    │
│                                                             │
│  POST /detect-scene                                         │
│    → YOLOv8 detects objects in frame                        │
│    → Map detected objects → scene type                      │
│    → Return scene_type + confidence + pose suggestions      │
│                                                             │
│  GET  /poses/{scene_type}                                   │
│    → Return list of pose suggestions for that scene         │
│    → Each pose: id, name, category, ghost_image_url,        │
│                 instructions, difficulty                    │
│                                                             │
│  POST /check-position                                       │
│    → MediaPipe detects human landmarks                      │
│    → Compare rough position against pose target zone        │
│    → Return is_in_position (bool) + simple hint             │
│                                                             │
│  GET  /scenes                                               │
│    → List all supported scene types                         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## Python Backend

### Project Structure

```
posepix-backend/
├── main.py                   # FastAPI entry point
├── scene_detector.py         # YOLOv8 scene detection
├── pose_library.py           # Pose database per scene
├── position_checker.py       # MediaPipe rough position check
├── models.py                 # Pydantic models
├── requirements.txt
└── poses/
    ├── bench/
    │   ├── sit_lean.png      # Ghost overlay images
    │   ├── sit_cross.png
    │   └── couple_bench.png
    ├── wall/
    ├── stairs/
    ├── bridge/
    ├── nature/
    └── generic/
```

### Scene → Object Mapping

YOLOv8 detects standard COCO objects, mapped to scene types:

```python
SCENE_MAP = {
    "bench":    ["bench"],
    "wall":     ["wall"],          # via YOLO custom or heuristic
    "stairs":   ["stairs"],
    "nature":   ["tree", "potted plant", "mountain"],
    "water":    ["boat", "surfboard"],
    "street":   ["car", "bus", "traffic light", "stop sign"],
    "cafe":     ["chair", "dining table", "cup"],
    "sports":   ["sports ball", "tennis racket", "bicycle"],
    "generic":  [],                # fallback
}
```

### Pose Library (50+ poses organized by scene)

Each scene has 5–10 pose suggestions:

```python
POSE_LIBRARY = {
    "bench": [
        {
            "id": "bench_sit_lean",
            "name": "Casual Lean",
            "category": "solo",
            "style": "cool",
            "instructions": "Sit sideways, lean back on one arm, cross legs",
            "ghost_image": "bench/sit_lean.png",
            "camera_angle": "slightly above eye level",
        },
        {
            "id": "bench_couple_close",
            "name": "Close Together",
            "category": "couple",
            "style": "natural",
            "instructions": "Sit close, one person leans on the other's shoulder",
            "ghost_image": "bench/couple_close.png",
            "camera_angle": "eye level",
        },
        # … more poses
    ],
    "stairs": [ … ],
    "wall":   [ … ],
    # etc.
}
```

### `main.py`

```python
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from scene_detector import SceneDetector
from pose_library import PoseLibrary
from position_checker import PositionChecker
from models import SceneResponse, PoseListResponse, PositionResponse
import uvicorn, io
from PIL import Image

app = FastAPI(title="PosePix API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"])
app.mount("/ghost-images", StaticFiles(directory="poses"), name="poses")

detector = SceneDetector()
library  = PoseLibrary()
checker  = PositionChecker()

@app.get("/health")
def health(): return {"status": "ok"}

@app.get("/scenes")
def list_scenes(): return library.list_scenes()

@app.get("/poses/{scene_type}", response_model=PoseListResponse)
def get_poses(scene_type: str):
    poses = library.get_poses(scene_type)
    if not poses:
        poses = library.get_poses("generic")
    return {"poses": poses}

@app.post("/detect-scene", response_model=SceneResponse)
async def detect_scene(file: UploadFile = File(...)):
    data = await file.read()
    img  = Image.open(io.BytesIO(data)).convert("RGB")
    scene_type, confidence, objects = detector.detect(img)
    poses = library.get_poses(scene_type)
    return {
        "scene_type": scene_type,
        "confidence": confidence,
        "detected_objects": objects,
        "pose_suggestions": poses,
    }

@app.post("/check-position", response_model=PositionResponse)
async def check_position(
    file: UploadFile = File(...),
    pose_id: str = "generic_stand"
):
    data = await file.read()
    img  = Image.open(io.BytesIO(data)).convert("RGB")
    result = checker.check(img, pose_id)
    return result

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, workers=2)
```

### `scene_detector.py`

```python
from ultralytics import YOLO
from PIL import Image
import numpy as np

SCENE_MAP = {
    "bench":   ["bench"],
    "nature":  ["tree", "potted plant"],
    "street":  ["car", "bus", "traffic light", "stop sign", "bicycle"],
    "cafe":    ["chair", "dining table", "cup", "bottle"],
    "sports":  ["sports ball", "tennis racket", "skateboard"],
    "water":   ["boat", "surfboard", "umbrella"],
    "stairs":  [],   # detected via edge heuristic
    "wall":    [],   # large uniform background heuristic
}

class SceneDetector:
    def __init__(self):
        self.model = YOLO("yolov8n.pt")  # nano = fastest, ~6ms on CPU

    def detect(self, img: Image.Image):
        results = self.model(img, verbose=False)[0]
        detected = [
            results.names[int(cls)]
            for cls in results.boxes.cls
            if float(results.boxes.conf[i]) > 0.4
            for i, cls in enumerate(results.boxes.cls)
        ]
        for scene, keywords in SCENE_MAP.items():
            for obj in detected:
                if obj in keywords:
                    return scene, 0.85, detected
        return "generic", 0.5, detected
```

### `position_checker.py`

Rough check — is a human visible and roughly centered in frame?

```python
import mediapipe as mp
from PIL import Image
import numpy as np

class PositionChecker:
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=0,       # lite = fastest
            min_detection_confidence=0.4,
        )

    def check(self, img: Image.Image, pose_id: str) -> dict:
        frame = np.array(img)
        results = self.pose.process(frame)
        if not results.pose_landmarks:
            return {
                "is_in_position": False,
                "hint": "Step back so your full body is visible",
                "person_detected": False,
            }
        lm = results.pose_landmarks.landmark
        # Check if key landmarks are visible and roughly centered
        hip_x = (lm[23].x + lm[24].x) / 2
        in_center = 0.2 < hip_x < 0.8
        return {
            "is_in_position": in_center,
            "hint": "Move into position" if not in_center else "Hold still!",
            "person_detected": True,
        }
```

### `requirements.txt`

```
fastapi==0.111.0
uvicorn[standard]==0.29.0
ultralytics==8.2.0
mediapipe==0.10.14
numpy==1.26.4
pillow==10.3.0
python-multipart==0.0.9
```

---

## Flutter Client

### File Structure

```
posepix/
├── lib/
│   ├── main.dart
│   ├── config/
│   │   └── api_config.dart
│   ├── core/
│   │   ├── scene_detector_service.dart   # POST /detect-scene every 1s
│   │   └── position_checker_service.dart # POST /check-position every 500ms
│   ├── models/
│   │   ├── scene_result.dart
│   │   └── pose_suggestion.dart
│   ├── painters/
│   │   └── ghost_overlay_painter.dart    # Semi-transparent pose overlay
│   ├── screens/
│   │   ├── home_screen.dart
│   │   ├── camera_screen.dart            # Main screen
│   │   ├── pose_picker_screen.dart       # Browse poses for a scene
│   │   └── result_screen.dart
│   ├── widgets/
│   │   ├── scene_badge.dart              # "📍 Bench detected"
│   │   ├── pose_card.dart
│   │   └── ghost_overlay.dart            # Draws ghost on camera
│   └── theme/
│       └── app_theme.dart
├── pubspec.yaml
└── android/app/src/main/AndroidManifest.xml
```

### Key Screens

#### `camera_screen.dart` (Main screen)

```
┌─────────────────────────────┐
│  ← Back          [Manual ▼] │  ← manually pick scene
│                             │
│   LIVE CAMERA PREVIEW       │
│                             │
│   👻 Ghost overlay          │  ← semi-transparent pose silhouette
│      (user positions        │
│       themselves here)      │
│                             │
│  ┌─────────────────────────┐│
│  │ 📍 Bench detected  85%  ││  ← scene badge (auto)
│  └─────────────────────────┘│
│                             │
│  ◀ [Casual Lean] [Sit&Lean] ▶  ← swipe through poses
│                             │
│     [ 📸 Capture ]          │
└─────────────────────────────┘
```

#### Ghost Overlay

- PNG silhouette of a human in the suggested pose
- Drawn at 35% opacity over the camera preview
- Scales to match the person's approximate position
- User just walks into the ghost shape

#### Auto-capture

- Every 500ms, sends frame to `/check-position`
- If `is_in_position = true` for 2 consecutive checks → auto-capture
- Flash animation + shutter sound on capture

### `api_config.dart`

```dart
class ApiConfig {
  static const String baseUrl = 'http://10.0.2.2:8000';
  // static const String baseUrl = 'http://192.168.1.x:8000'; // real device
  // static const String baseUrl = 'https://your-server.com'; // production

  static const int sceneDetectIntervalMs = 1000; // check scene every 1 second
  static const int positionCheckIntervalMs = 500; // check position every 500ms
  static const int sceneFrameWidth = 320;
  static const int sceneFrameHeight = 240;
  static const int jpegQuality = 60;
  static const int positionConfirmFrames = 2; // need 2 consecutive hits to capture
}
```

---

## Pose Library Overview (50+ poses)

| Scene | Solo Poses | Couple Poses |
|---|---|---|
| Bench | Casual lean, sit cross-legged, arms-on-back | Shoulder lean, hands intertwined, looking at each other |
| Wall | Lean shoulder, arms crossed, looking away | Back-to-back, face-to-wall lean, hand on wall |
| Stairs | Sit on steps, stand mid-stair, look-down | Side by side sitting, one above one below |
| Bridge | Lean on railing, look-into-distance | Arms around, both looking out |
| Nature | Stand among trees, sit on ground, arms up | Walking hand in hand, sitting under tree |
| Street | Walk-shot, look-back, candid-walk | Holding hands walking, one spins other |
| Cafe | Holding coffee, chin on hand, window-gaze | Across table, sharing a drink |
| Generic | 5 universal poses that work anywhere | 3 universal couple poses |

---

## Performance Targets

| Metric | Value |
|---|---|
| Scene detection interval | 1 per second |
| Position check interval | 2 per second |
| Scene detection latency (LAN) | ~80ms |
| Frame sent size | ~15KB (320×240, q=60) |
| Ghost overlay render | 60fps (static PNG, no computation) |
| Flutter UI thread | Never blocked |

---

## Low-End Device Checklist

- [x] YOLOv8 nano on server (not on device)
- [x] MediaPipe Lite on server (complexity=0)
- [x] Ghost overlay is a static PNG — zero GPU cost on device
- [x] Scene detection only 1×/sec — minimal network load
- [x] `compute()` isolate for frame compression
- [x] Camera at `ResolutionPreset.low` by default
- [x] No on-device ML at all

---

## Deployment

```bash
# Backend
cd posepix-backend
pip install -r requirements.txt
python main.py

# Port forward for real device
adb reverse tcp:8000 tcp:8000

# Flutter
cd posepix
flutter pub get
flutter run --release
```

---

## Open Questions

1. **App name**: "PosePix"? or keep "ArPix"? or something else?
2. **Ghost overlay style**: Illustrated silhouette (like a magazine cutout) or simple skeleton lines?
3. **Offline mode**: Show generic poses without server? Or require connection?
