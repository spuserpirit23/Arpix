"""
Scene detector using CLIP via sentence-transformers.
Runs on CPU only — no GPU needed.
Install: pip install sentence-transformers
"""
import os
os.environ["TRANSFORMERS_OFFLINE"] = "0"

from PIL import Image
import numpy as np

SCENE_DESCRIPTIONS = {
    "wall": [
        "a smooth empty wall with no objects",
        "a plain beige or white wall indoors",
        "a flat painted wall background",
        "an empty interior room wall",
        "a solid color wall background for portrait",
        "a brick wall or concrete wall outdoors",
    ],
    "stairs": [
        "a staircase with multiple steps going upward",
        "stone stairs outdoors with many steps",
        "a set of steps leading to a building entrance",
        "concrete stairs in a public space",
        "steps going up or down outside a building",
    ],
    "bench": [
        "a park bench in a garden or plaza",
        "a wooden or metal bench to sit on outdoors",
        "a bench in a park surrounded by nature",
        "a public bench on a street or square",
    ],
    "bridge": [
        "a bridge structure spanning over water or a road",
        "a pedestrian bridge with railings over a river",
        "a scenic bridge in a city or park",
    ],
    "nature": [
        "trees grass and plants in a natural outdoor setting",
        "a forest with green trees and foliage",
        "a park with grass flowers and vegetation",
        "mountains hills or scenic natural landscape",
        "a garden with flowers and greenery",
    ],
    "street": [
        "a road or street in a city with vehicles and buildings",
        "an urban street with cars traffic and sidewalks",
        "a busy city intersection or crosswalk",
        "a city sidewalk with buildings on both sides",
    ],
    "cafe": [
        "a cafe or coffee shop interior with tables and chairs",
        "a restaurant with people sitting at tables",
        "an indoor dining area with cups and food",
        "a cozy coffee shop with warm lighting",
    ],
    "water": [
        "a lake river or ocean with water",
        "a beach with sand and ocean waves",
        "a water fountain in a public plaza or park",
        "a waterfall in nature",
        "a pond or stream in a garden",
    ],
    "monument": [
        "a monument statue or sculpture outdoors",
        "a historical building or famous landmark",
        "a famous tower arch or public structure",
        "ancient ruins or historical architecture",
    ],
}


class SceneDetector:
    def __init__(self):
        self._model = None
        self._text_embs = None
        self._text_labels = None

    def _load_model(self):
        if self._model is not None:
            return
        try:
            from sentence_transformers import SentenceTransformer
            print("[INFO] Loading CLIP scene detector (CPU mode)...")
            self._model = SentenceTransformer('clip-ViT-B-32')

            all_descs, all_labels = [], []
            for scene, descs in SCENE_DESCRIPTIONS.items():
                for d in descs:
                    all_descs.append(d)
                    all_labels.append(scene)

            self._text_embs = self._model.encode(
                all_descs, convert_to_tensor=True, show_progress_bar=False
            )
            self._text_labels = all_labels
            print("[INFO] CLIP scene detector ready!")

        except ImportError:
            print("[WARNING] sentence-transformers not installed. Run: pip install sentence-transformers")
            self._model = "fallback"
        except Exception as e:
            print(f"[WARNING] CLIP failed: {e}. Using heuristic fallback.")
            self._model = "fallback"

    def detect(self, img: Image.Image) -> tuple[str, float, list[str]]:
        self._load_model()

        if self._model == "fallback":
            return self._heuristic_detect(img)

        try:
            from sentence_transformers import util
            img_emb = self._model.encode(
                img.convert("RGB"), convert_to_tensor=True
            )
            sims = util.cos_sim(img_emb, self._text_embs)[0]

            scene_scores: dict[str, list] = {}
            for label, sim in zip(self._text_labels, sims):
                scene_scores.setdefault(label, []).append(float(sim))

            scene_avg = {k: sum(v)/len(v) for k, v in scene_scores.items()}
            best_scene = max(scene_avg, key=lambda s: scene_avg[s])
            confidence = float(min(scene_avg[best_scene] * 3.5, 0.99))
            return best_scene, round(confidence, 2), []

        except Exception as e:
            print(f"[ERROR] CLIP inference failed: {e}")
            return self._heuristic_detect(img)

    def _heuristic_detect(self, img: Image.Image) -> tuple[str, float, list[str]]:
        small = img.resize((128, 128))
        arr = np.array(small, dtype=np.float32)
        r = arr[:, :, 0].mean()
        g = arr[:, :, 1].mean()
        b = arr[:, :, 2].mean()
        gray = arr.mean(axis=2)
        dx = np.abs(np.diff(gray, axis=1)).mean()
        dy = np.abs(np.diff(gray, axis=0)).mean()
        texture = (dx + dy) / 2
        std = arr.std(axis=(0, 1)).mean()
        dy2 = np.abs(np.diff(gray, axis=0))
        row_means = dy2.mean(axis=1)
        threshold = row_means.mean() + row_means.std()
        h_lines = (row_means > threshold).sum() / len(row_means)

        if h_lines > 0.30 and texture > 6:
            return "stairs", 0.55, []
        if texture < 5 and std < 45 and abs(r-g) < 40 and abs(g-b) < 40:
            return "wall", 0.60, []
        if g > r * 1.1 and g > b * 1.1 and g > 90:
            return "nature", 0.60, []
        if b > r * 1.2 and b > g * 1.1 and b > 100:
            return "water", 0.55, []
        return "generic", 0.35, []