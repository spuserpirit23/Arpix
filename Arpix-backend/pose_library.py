"""
Pose library — 50+ poses organized by scene type.
Each pose has a ghost_image_url pointing to a PNG served by the backend.
Ghost images should be placed in poses/{scene}/*.png
"""

BASE_URL = "http://localhost:8000"   # overridden in main.py at startup

POSE_LIBRARY: dict[str, list[dict]] = {

    # ── BENCH ────────────────────────────────────────────────────────────────
    "bench": [
        {
            "id": "bench_casual_lean",
            "name": "Casual Lean",
            "category": "solo",
            "style": "cool",
            "instructions": "Sit sideways on the bench, lean back on one arm, cross your legs, look slightly away from camera",
            "camera_angle": "Slightly above eye level, 3-4 feet away",
            "difficulty": "easy",
            "ghost_image": "bench/casual_lean.png",
        },
        {
            "id": "bench_sit_forward",
            "name": "Sit & Think",
            "category": "solo",
            "style": "natural",
            "instructions": "Sit facing forward, lean elbows on knees, look down or slightly forward — candid vibe",
            "camera_angle": "Eye level, slightly to the side",
            "difficulty": "easy",
            "ghost_image": "bench/sit_forward.png",
        },
        {
            "id": "bench_arms_spread",
            "name": "Relaxed Spread",
            "category": "solo",
            "style": "cool",
            "instructions": "Sit with arms spread wide on bench back, legs slightly apart, chin up, confident look",
            "camera_angle": "Slightly low angle, 5 feet away",
            "difficulty": "easy",
            "ghost_image": "bench/arms_spread.png",
        },
        {
            "id": "bench_side_profile",
            "name": "Side Profile",
            "category": "solo",
            "style": "natural",
            "instructions": "Sit sideways, both feet on ground, look straight ahead — clean profile shot",
            "camera_angle": "Direct side angle, eye level",
            "difficulty": "easy",
            "ghost_image": "bench/side_profile.png",
        },
        {
            "id": "bench_couple_lean",
            "name": "Shoulder Lean",
            "category": "couple",
            "style": "natural",
            "instructions": "One person leans head on other's shoulder, both sit close, hands together on lap",
            "camera_angle": "Slightly above, 5-6 feet away",
            "difficulty": "easy",
            "ghost_image": "bench/couple_lean.png",
        },
        {
            "id": "bench_couple_facing",
            "name": "Face to Face",
            "category": "couple",
            "style": "cool",
            "instructions": "Sit facing each other on the bench, knees touching, holding both hands, gazing at each other",
            "camera_angle": "45 degree angle, eye level",
            "difficulty": "medium",
            "ghost_image": "bench/couple_facing.png",
        },
    ],

    # ── WALL ─────────────────────────────────────────────────────────────────
    "wall": [
        {
            "id": "wall_lean_shoulder",
            "name": "Shoulder Lean",
            "category": "solo",
            "style": "cool",
            "instructions": "Lean one shoulder against wall, arms crossed or one hand in pocket, look away from camera",
            "camera_angle": "Slightly low angle, 4-5 feet away",
            "difficulty": "easy",
            "ghost_image": "wall/lean_shoulder.png",
        },
        {
            "id": "wall_back_lean",
            "name": "Back Against Wall",
            "category": "solo",
            "style": "cool",
            "instructions": "Back flat against wall, one leg slightly bent, arms at sides or one hand raised to wall",
            "camera_angle": "Straight on or slight angle, eye level",
            "difficulty": "easy",
            "ghost_image": "wall/back_lean.png",
        },
        {
            "id": "wall_look_away",
            "name": "Look Away",
            "category": "solo",
            "style": "natural",
            "instructions": "Stand near wall, body slightly angled, look to the side — candid magazine look",
            "camera_angle": "Eye level, 4 feet away",
            "difficulty": "easy",
            "ghost_image": "wall/look_away.png",
        },
        {
            "id": "wall_hand_up",
            "name": "Hand on Wall",
            "category": "solo",
            "style": "cool",
            "instructions": "One arm raised, hand flat on wall above head, body leaning in, look down or at camera",
            "camera_angle": "Slightly low angle, 3-4 feet",
            "difficulty": "medium",
            "ghost_image": "wall/hand_up.png",
        },
        {
            "id": "wall_couple_back",
            "name": "Back to Back",
            "category": "couple",
            "style": "cool",
            "instructions": "Both stand back-to-back against wall, arms crossed, look in opposite directions",
            "camera_angle": "Straight on, eye level, 6 feet away",
            "difficulty": "easy",
            "ghost_image": "wall/couple_back.png",
        },
        {
            "id": "wall_couple_lean_in",
            "name": "Lean In",
            "category": "couple",
            "style": "natural",
            "instructions": "One person leans against wall, other leans in close face-to-face, forehead to forehead",
            "camera_angle": "Side angle, eye level",
            "difficulty": "medium",
            "ghost_image": "wall/couple_lean_in.png",
        },
    ],

    # ── STAIRS ───────────────────────────────────────────────────────────────
    "stairs": [
        {
            "id": "stairs_sit_mid",
            "name": "Mid-Stair Sit",
            "category": "solo",
            "style": "natural",
            "instructions": "Sit on a middle step, elbows on knees, look down the stairs or at camera",
            "camera_angle": "Low angle from bottom of stairs",
            "difficulty": "easy",
            "ghost_image": "stairs/sit_mid.png",
        },
        {
            "id": "stairs_walk_look_back",
            "name": "Walk & Look Back",
            "category": "solo",
            "style": "cool",
            "instructions": "Walk up the stairs, look back over shoulder mid-step — caught in motion look",
            "camera_angle": "From bottom, low angle",
            "difficulty": "medium",
            "ghost_image": "stairs/walk_look_back.png",
        },
        {
            "id": "stairs_stand_top",
            "name": "Top of Stairs",
            "category": "solo",
            "style": "cool",
            "instructions": "Stand at top of stairs, one foot one step lower, hand on railing, look down at camera",
            "camera_angle": "From bottom, looking up",
            "difficulty": "easy",
            "ghost_image": "stairs/stand_top.png",
        },
        {
            "id": "stairs_couple_levels",
            "name": "Different Levels",
            "category": "couple",
            "style": "cool",
            "instructions": "One person 2-3 steps above the other, top person hands on lower person's shoulders",
            "camera_angle": "Side angle, eye level to top person",
            "difficulty": "medium",
            "ghost_image": "stairs/couple_levels.png",
        },
        {
            "id": "stairs_couple_sit",
            "name": "Sit Together",
            "category": "couple",
            "style": "natural",
            "instructions": "Both sit on the same step close together, holding hands, looking at each other",
            "camera_angle": "Slightly above, side angle",
            "difficulty": "easy",
            "ghost_image": "stairs/couple_sit.png",
        },
    ],

    # ── BRIDGE ───────────────────────────────────────────────────────────────
    "bridge": [
        {
            "id": "bridge_railing_lean",
            "name": "Railing Lean",
            "category": "solo",
            "style": "natural",
            "instructions": "Lean both arms on railing, look into the distance — dreamy travel vibe",
            "camera_angle": "Side angle, eye level",
            "difficulty": "easy",
            "ghost_image": "bridge/railing_lean.png",
        },
        {
            "id": "bridge_look_down",
            "name": "Looking Down",
            "category": "solo",
            "style": "cool",
            "instructions": "Stand at railing, lean slightly over, look down at water — show the view",
            "camera_angle": "Behind and slightly above",
            "difficulty": "easy",
            "ghost_image": "bridge/look_down.png",
        },
        {
            "id": "bridge_arms_out",
            "name": "Arms Wide Open",
            "category": "solo",
            "style": "cool",
            "instructions": "Stand facing camera, arms stretched wide, bridge behind you — iconic travel shot",
            "camera_angle": "Low angle, 6-8 feet away",
            "difficulty": "easy",
            "ghost_image": "bridge/arms_out.png",
        },
        {
            "id": "bridge_couple_railing",
            "name": "Together at Railing",
            "category": "couple",
            "style": "natural",
            "instructions": "Both lean on railing side by side, one arm around each other, looking at view",
            "camera_angle": "Side angle or slight behind",
            "difficulty": "easy",
            "ghost_image": "bridge/couple_railing.png",
        },
    ],

    # ── NATURE ───────────────────────────────────────────────────────────────
    "nature": [
        {
            "id": "nature_arms_up",
            "name": "Arms to the Sky",
            "category": "solo",
            "style": "cool",
            "instructions": "Stand with arms raised wide open, face up toward sky — free, joyful energy",
            "camera_angle": "Low angle, 5-6 feet away",
            "difficulty": "easy",
            "ghost_image": "nature/arms_up.png",
        },
        {
            "id": "nature_sit_ground",
            "name": "Sit on Ground",
            "category": "solo",
            "style": "natural",
            "instructions": "Sit cross-legged on grass, hands in lap, look to the side — peaceful and candid",
            "camera_angle": "Eye level or slightly above",
            "difficulty": "easy",
            "ghost_image": "nature/sit_ground.png",
        },
        {
            "id": "nature_walk_path",
            "name": "Walking Away",
            "category": "solo",
            "style": "natural",
            "instructions": "Walk away from camera down a path, look back over one shoulder — travel blogger look",
            "camera_angle": "From behind, eye level",
            "difficulty": "easy",
            "ghost_image": "nature/walk_path.png",
        },
        {
            "id": "nature_lean_tree",
            "name": "Tree Lean",
            "category": "solo",
            "style": "cool",
            "instructions": "Lean against a tree, one arm up on trunk, other hand in pocket, look away",
            "camera_angle": "Slight angle, eye level",
            "difficulty": "easy",
            "ghost_image": "nature/lean_tree.png",
        },
        {
            "id": "nature_couple_walk",
            "name": "Walk Together",
            "category": "couple",
            "style": "natural",
            "instructions": "Walk hand in hand away from camera, look at each other and laugh",
            "camera_angle": "From behind, eye level",
            "difficulty": "easy",
            "ghost_image": "nature/couple_walk.png",
        },
        {
            "id": "nature_couple_sit",
            "name": "Sit Under Tree",
            "category": "couple",
            "style": "natural",
            "instructions": "Both sit under a tree, one between the other's legs, leaning back on their chest",
            "camera_angle": "Slightly above, front angle",
            "difficulty": "easy",
            "ghost_image": "nature/couple_sit.png",
        },
    ],

    # ── STREET ───────────────────────────────────────────────────────────────
    "street": [
        {
            "id": "street_candid_walk",
            "name": "Candid Walk",
            "category": "solo",
            "style": "natural",
            "instructions": "Walk naturally toward camera, look slightly to the side, slight smile — street style",
            "camera_angle": "Eye level, 8-10 feet ahead",
            "difficulty": "easy",
            "ghost_image": "street/candid_walk.png",
        },
        {
            "id": "street_look_back",
            "name": "Look Back",
            "category": "solo",
            "style": "cool",
            "instructions": "Walk away from camera, look back over shoulder — mysterious street look",
            "camera_angle": "From behind, eye level",
            "difficulty": "easy",
            "ghost_image": "street/look_back.png",
        },
        {
            "id": "street_crossing",
            "name": "Crosswalk Pose",
            "category": "solo",
            "style": "cool",
            "instructions": "Stand in crosswalk, arms slightly out, chin up, look straight at camera — bold look",
            "camera_angle": "Low angle, 6 feet away",
            "difficulty": "medium",
            "ghost_image": "street/crossing.png",
        },
        {
            "id": "street_couple_walk",
            "name": "Walk Together",
            "category": "couple",
            "style": "natural",
            "instructions": "Walk side by side toward camera holding hands, talking and laughing naturally",
            "camera_angle": "Eye level, 10 feet ahead",
            "difficulty": "easy",
            "ghost_image": "street/couple_walk.png",
        },
    ],

    # ── CAFE ─────────────────────────────────────────────────────────────────
    "cafe": [
        {
            "id": "cafe_window_gaze",
            "name": "Window Gaze",
            "category": "solo",
            "style": "natural",
            "instructions": "Sit by window, hold cup with both hands, look out the window — cozy and dreamy",
            "camera_angle": "Side angle, eye level",
            "difficulty": "easy",
            "ghost_image": "cafe/window_gaze.png",
        },
        {
            "id": "cafe_chin_hand",
            "name": "Chin on Hand",
            "category": "solo",
            "style": "cool",
            "instructions": "Sit at table, rest chin on hand, look at camera or slightly off — thoughtful look",
            "camera_angle": "Slightly above, 3 feet away",
            "difficulty": "easy",
            "ghost_image": "cafe/chin_hand.png",
        },
        {
            "id": "cafe_couple_table",
            "name": "Across the Table",
            "category": "couple",
            "style": "natural",
            "instructions": "Sit across from each other, leaning in, hands touching on table, smiling",
            "camera_angle": "Side angle, eye level",
            "difficulty": "easy",
            "ghost_image": "cafe/couple_table.png",
        },
    ],

    # ── GENERIC (fallback for any scene) ─────────────────────────────────────
    "generic": [
        {
            "id": "generic_stand_confident",
            "name": "Confident Stand",
            "category": "solo",
            "style": "cool",
            "instructions": "Stand straight, one hand in pocket, chin slightly up, look directly at camera",
            "camera_angle": "Slight low angle, 5-6 feet away",
            "difficulty": "easy",
            "ghost_image": "generic/confident_stand.png",
        },
        {
            "id": "generic_walk_toward",
            "name": "Walk Toward",
            "category": "solo",
            "style": "cool",
            "instructions": "Walk directly toward camera with purpose, look straight into lens — powerful look",
            "camera_angle": "Eye level, 10 feet away",
            "difficulty": "easy",
            "ghost_image": "generic/walk_toward.png",
        },
        {
            "id": "generic_look_up",
            "name": "Look Up",
            "category": "solo",
            "style": "natural",
            "instructions": "Stand or sit, tilt head slightly up, look at something above — contemplative vibe",
            "camera_angle": "Low angle to show face and sky",
            "difficulty": "easy",
            "ghost_image": "generic/look_up.png",
        },
        {
            "id": "generic_spin",
            "name": "The Spin",
            "category": "solo",
            "style": "cool",
            "instructions": "Spin slowly in place, photographer captures mid-spin — fun and dynamic",
            "camera_angle": "Eye level, 5 feet away",
            "difficulty": "medium",
            "ghost_image": "generic/spin.png",
        },
        {
            "id": "generic_couple_hug",
            "name": "Classic Hug",
            "category": "couple",
            "style": "natural",
            "instructions": "One person hugs from behind, both look at camera and smile",
            "camera_angle": "Eye level, 5-6 feet away",
            "difficulty": "easy",
            "ghost_image": "generic/couple_hug.png",
        },
        {
            "id": "generic_couple_spin",
            "name": "The Spin Together",
            "category": "couple",
            "style": "cool",
            "instructions": "Hold both hands, one person spins the other — capture mid-spin for magic shot",
            "camera_angle": "Eye level, 6-8 feet away",
            "difficulty": "medium",
            "ghost_image": "generic/couple_spin.png",
        },
    ],
}


class PoseLibrary:
    def get_poses(self, scene_type: str, base_url: str = "") -> list[dict]:
        poses = POSE_LIBRARY.get(scene_type, POSE_LIBRARY["generic"])
        result = []
        for p in poses:
            pose = dict(p)
            pose["ghost_image_url"] = f"{base_url}/ghost-images/{pose.pop('ghost_image')}"
            result.append(pose)
        return result

    def list_scenes(self) -> dict:
        return {
            "scenes": list(POSE_LIBRARY.keys()),
            "total_poses": sum(len(v) for v in POSE_LIBRARY.values()),
        }

    def get_all_pose_ids(self) -> list[str]:
        return [
            p["id"]
            for poses in POSE_LIBRARY.values()
            for p in poses
        ]
