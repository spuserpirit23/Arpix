from pydantic import BaseModel
from typing import Literal


# ── Pose Suggestion ──────────────────────────────────────────────────────────

class PoseSuggestion(BaseModel):
    id: str
    name: str
    category: Literal["solo", "couple"]
    style: Literal["cool", "natural", "both"]
    instructions: str
    camera_angle: str
    difficulty: Literal["easy", "medium", "hard"]
    ghost_image_url: str          # served from /ghost-images/...


class PoseListResponse(BaseModel):
    scene_type: str
    poses: list[PoseSuggestion]


# ── Scene Detection ───────────────────────────────────────────────────────────

class SceneResponse(BaseModel):
    scene_type: str               # bench | wall | stairs | bridge | nature | street | cafe | generic
    confidence: float             # 0.0 – 1.0
    detected_objects: list[str]   # raw YOLO labels
    pose_suggestions: list[PoseSuggestion]


# ── Position Check ────────────────────────────────────────────────────────────

class PositionResponse(BaseModel):
    person_detected: bool
    is_in_position: bool
    hint: str                     # simple text hint shown to user
