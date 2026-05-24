"""
CLIP-based pose recommender.
Ranks poses by semantic similarity to the scene image.
"""

from PIL import Image

POSE_DESCRIPTIONS = {
    "bench_casual_lean":    "person sitting sideways on bench leaning back casually relaxed cool outdoor",
    "bench_sit_forward":    "person sitting on bench leaning forward elbows on knees thoughtful candid natural",
    "bench_arms_spread":    "person sitting confidently on bench arms wide spread bold confident pose",
    "bench_side_profile":   "person sitting sideways on bench clean side profile shot natural elegant",
    "bench_couple_lean":    "couple sitting together on bench one leaning on other shoulder romantic tender",
    "bench_couple_facing":  "couple sitting facing each other on bench holding hands romantic intimate",
    "wall_lean_shoulder":   "person leaning shoulder against wall cool street style urban fashion pose",
    "wall_back_lean":       "person leaning back against wall standing straight confident portrait",
    "wall_look_away":       "person standing near wall looking away candid natural magazine style",
    "wall_hand_up":         "person with one arm raised hand on wall above head dramatic cool pose",
    "wall_couple_back":     "couple standing back to back against wall cool confident independent",
    "wall_couple_lean_in":  "couple leaning in close face to face against wall romantic intimate tender",
    "stairs_sit_mid":       "person sitting on middle step of stairs casual relaxed candid",
    "stairs_walk_look_back":"person walking up stairs looking back over shoulder dynamic energetic cool",
    "stairs_stand_top":     "person standing at top of stairs looking down confident powerful",
    "stairs_couple_levels": "couple on stairs at different levels dynamic creative pose",
    "stairs_couple_sit":    "couple sitting together on stairs holding hands romantic sweet",
    "bridge_railing_lean":  "person leaning on bridge railing looking into distance dreamy romantic scenic",
    "bridge_look_down":     "person on bridge leaning over railing looking down at water scenic",
    "bridge_arms_out":      "person on bridge arms wide open embracing freedom travel iconic energetic",
    "bridge_couple_railing":"couple on bridge leaning on railing together looking at scenic view romantic",
    "nature_arms_up":       "person in nature outdoors arms raised to sky joyful free happy energetic",
    "nature_sit_ground":    "person sitting cross legged on grass in park peaceful calm natural candid",
    "nature_walk_path":     "person walking away down nature path looking back travel blogger candid",
    "nature_lean_tree":     "person leaning against tree in forest or park cool casual natural",
    "nature_couple_walk":   "couple walking hand in hand through nature path romantic candid happy",
    "nature_couple_sit":    "couple sitting together under tree in nature romantic intimate cozy",
    "street_candid_walk":   "person walking naturally on city street candid street style fashion shot",
    "street_look_back":     "person walking on street looking back over shoulder mysterious cool urban",
    "street_crossing":      "person standing bold on city crosswalk arms out confident urban fashion",
    "street_couple_walk":   "couple walking together on city street holding hands natural candid urban",
    "cafe_window_gaze":     "person sitting in cafe by window holding coffee looking out dreamy cozy",
    "cafe_chin_hand":       "person sitting at cafe table chin resting on hand thoughtful elegant portrait",
    "cafe_couple_table":    "couple sitting across cafe table leaning in smiling romantic date scene",
    "generic_confident_stand": "person standing straight confident hand in pocket looking at camera portrait",
    "generic_walk_toward":  "person walking directly toward camera with purpose powerful dynamic shot",
    "generic_look_up":      "person looking up at sky contemplative thoughtful natural candid portrait",
    "generic_spin":         "person spinning turning around fun dynamic energetic playful action shot",
    "generic_couple_hug":   "couple hugging one from behind smiling romantic sweet natural portrait",
    "generic_couple_spin":  "couple spinning dancing one spinning the other playful fun romantic dynamic",
}

SCENE_TAGS = {
    "bench_casual_lean": "bench", "bench_sit_forward": "bench",
    "bench_arms_spread": "bench", "bench_side_profile": "bench",
    "bench_couple_lean": "bench", "bench_couple_facing": "bench",
    "wall_lean_shoulder": "wall", "wall_back_lean": "wall",
    "wall_look_away": "wall", "wall_hand_up": "wall",
    "wall_couple_back": "wall", "wall_couple_lean_in": "wall",
    "stairs_sit_mid": "stairs", "stairs_walk_look_back": "stairs",
    "stairs_stand_top": "stairs", "stairs_couple_levels": "stairs",
    "stairs_couple_sit": "stairs",
    "bridge_railing_lean": "bridge", "bridge_look_down": "bridge",
    "bridge_arms_out": "bridge", "bridge_couple_railing": "bridge",
    "nature_arms_up": "nature", "nature_sit_ground": "nature",
    "nature_walk_path": "nature", "nature_lean_tree": "nature",
    "nature_couple_walk": "nature", "nature_couple_sit": "nature",
    "street_candid_walk": "street", "street_look_back": "street",
    "street_crossing": "street", "street_couple_walk": "street",
    "cafe_window_gaze": "cafe", "cafe_chin_hand": "cafe",
    "cafe_couple_table": "cafe",
    "generic_confident_stand": "generic", "generic_walk_toward": "generic",
    "generic_look_up": "generic", "generic_spin": "generic",
    "generic_couple_hug": "generic", "generic_couple_spin": "generic",
}

COUPLE_POSES = {
    "bench_couple_lean", "bench_couple_facing",
    "wall_couple_back", "wall_couple_lean_in",
    "stairs_couple_levels", "stairs_couple_sit",
    "bridge_couple_railing",
    "nature_couple_walk", "nature_couple_sit",
    "street_couple_walk",
    "cafe_couple_table",
    "generic_couple_hug", "generic_couple_spin",
}


class PoseRecommender:
    def __init__(self):
        self._model = None
        self._pose_embs = None
        self._pose_ids = None

    def _load(self):
        if self._model is not None:
            return
        try:
            from sentence_transformers import SentenceTransformer
            print("[INFO] Loading CLIP pose recommender...")
            self._model = SentenceTransformer('clip-ViT-B-32')

            ids = list(POSE_DESCRIPTIONS.keys())
            texts = [POSE_DESCRIPTIONS[i] for i in ids]
            self._pose_embs = self._model.encode(
                texts, convert_to_tensor=True, show_progress_bar=False
            )
            self._pose_ids = ids
            print(f"[INFO] Pose recommender ready — {len(ids)} poses indexed!")

        except Exception as e:
            print(f"[WARNING] Pose recommender unavailable: {e}")
            self._model = "fallback"

    def recommend(self, img: Image.Image, scene_type: str,
                  category: str = "all", top_k: int = 5) -> list[dict]:
        self._load()

        if self._model == "fallback":
            return self._fallback(scene_type, category, top_k)

        try:
            from sentence_transformers import util
            img_emb = self._model.encode(
                img.convert("RGB"), convert_to_tensor=True
            )
            sims = util.cos_sim(img_emb, self._pose_embs)[0]

            scored = []
            for pose_id, sim in zip(self._pose_ids, sims):
                # Category filter
                is_couple = pose_id in COUPLE_POSES
                if category == "solo" and is_couple:
                    continue
                if category == "couple" and not is_couple:
                    continue

                # Boost poses matching detected scene
                boost = 0.05 if SCENE_TAGS.get(pose_id) == scene_type else 0.0
                scored.append({
                    "pose_id": pose_id,
                    "score": float(sim) + boost,
                })

            scored.sort(key=lambda x: -x["score"])
            return scored[:top_k]

        except Exception as e:
            print(f"[ERROR] CLIP recommend failed: {e}")
            return self._fallback(scene_type, category, top_k)

    def _fallback(self, scene_type: str, category: str, top_k: int) -> list[dict]:
        results = []
        for pose_id in POSE_DESCRIPTIONS:
            is_couple = pose_id in COUPLE_POSES
            if category == "solo" and is_couple:
                continue
            if category == "couple" and not is_couple:
                continue
            score = 1.0 if SCENE_TAGS.get(pose_id) == scene_type else 0.5
            results.append({"pose_id": pose_id, "score": score})
        results.sort(key=lambda x: -x["score"])
        return results[:top_k]