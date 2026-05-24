"""
PosePix Backend
"""
import os
import asyncio
asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Patch torch FIRST
try:
    import torch
    _orig = torch.load
    def _patched(f, *a, **kw):
        kw["weights_only"] = False
        return _orig(f, *a, **kw)
    torch.load = _patched
    print("[INFO] torch.load patched for PyTorch 2.6+")
except Exception as e:
    print(f"[WARNING] torch patch failed: {e}")

import io
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, File, Query, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from PIL import Image

from models import SceneResponse, PoseListResponse, PositionResponse
from scene_detector import SceneDetector
from pose_library import PoseLibrary
from pose_recommender import PoseRecommender
from position_checker import PositionChecker

detector    = SceneDetector()
library     = PoseLibrary()
recommender = PoseRecommender()
checker     = PositionChecker()

POSES_DIR = os.path.join(os.path.dirname(__file__), "poses")
os.makedirs(POSES_DIR, exist_ok=True)

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("[STARTUP] Loading AI models...")
    png_count = sum(1 for _, _, files in os.walk(POSES_DIR)
                    for f in files if f.endswith(".png"))
    if png_count == 0:
        print("[STARTUP] Generating ghost images...")
        import ghost_generator
        ghost_generator.generate_all()
    detector._load_model()
    recommender._load()
    checker._load()
    print("[STARTUP] Ready!")
    yield
    checker.close()
    print("[SHUTDOWN] Done.")

app = FastAPI(title="PosePix API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

def _base_url() -> str:
    return os.getenv("SERVER_HOST", "https://enforcer-lukewarm-hasty.ngrok-free.dev")

@app.get("/ghost-images/{scene}/{filename}")
async def serve_ghost(scene: str, filename: str):
    path = os.path.join(POSES_DIR, scene, filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Ghost image not found")
    return FileResponse(path, media_type="image/png", headers={
        "Access-Control-Allow-Origin": "*",
        "Cache-Control": "public, max-age=3600",
    })

@app.get("/health")
def health():
    png_count = sum(1 for _, _, files in os.walk(POSES_DIR)
                    for f in files if f.endswith(".png"))
    return {
        "status": "ok",
        "version": "1.0.0",
        "scenes_supported": len(library.list_scenes()["scenes"]),
        "total_poses": library.list_scenes()["total_poses"],
        "ghost_images": png_count,
    }

@app.get("/scenes")
def list_scenes():
    return library.list_scenes()

@app.get("/poses/{scene_type}", response_model=PoseListResponse)
def get_poses(scene_type: str, category: str = Query(default="all")):
    base_url = _base_url()
    poses = library.get_poses(scene_type, base_url=base_url)
    if not poses:
        poses = library.get_poses("generic", base_url=base_url)
        scene_type = "generic"
    if category in ("solo", "couple"):
        poses = [p for p in poses if p["category"] == category]
    return {"scene_type": scene_type, "poses": poses}

@app.get("/poses/{scene_type}/random")
def get_random_pose(scene_type: str, category: str = Query(default="all")):
    import random
    base_url = _base_url()
    poses = library.get_poses(scene_type, base_url=base_url)
    if not poses:
        poses = library.get_poses("generic", base_url=base_url)
    if category in ("solo", "couple"):
        poses = [p for p in poses if p["category"] == category]
    if not poses:
        raise HTTPException(status_code=404, detail="No poses found")
    return random.choice(poses)

@app.post("/detect-scene", response_model=SceneResponse)
async def detect_scene(file: UploadFile = File(...)):
    data = await file.read()
    try:
        img = Image.open(io.BytesIO(data)).convert("RGB")
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid image")
    scene_type, confidence, objects = detector.detect(img)
    poses = library.get_poses(scene_type, base_url=_base_url())
    return {
        "scene_type": scene_type,
        "confidence": round(confidence, 2),
        "detected_objects": objects,
        "pose_suggestions": poses,
    }

@app.post("/recommend-poses")
async def recommend_poses(
    file: UploadFile = File(...),
    category: str = Query(default="all", description="solo | couple | all"),
    top_k: int = Query(default=5),
):
    data = await file.read()
    try:
        img = Image.open(io.BytesIO(data)).convert("RGB")
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid image")

    scene_type, confidence, _ = detector.detect(img)
    ranked = recommender.recommend(img, scene_type, category, top_k)

    base_url = _base_url()
    all_poses = {}
    for scene in library.list_scenes()["scenes"]:
        for p in library.get_poses(scene, base_url=base_url):
            all_poses[p["id"]] = p

    results = []
    for item in ranked:
        pose = all_poses.get(item["pose_id"])
        if pose:
            p = dict(pose)
            p["relevance_score"] = round(item["score"], 4)
            results.append(p)

    return {
        "scene_type": scene_type,
        "confidence": round(confidence, 2),
        "category_filter": category,
        "recommended_poses": results,
    }

@app.post("/check-position", response_model=PositionResponse)
async def check_position(
    file: UploadFile = File(...),
    pose_id: str = Query(default="generic_stand_confident"),
):
    data = await file.read()
    try:
        img = Image.open(io.BytesIO(data)).convert("RGB")
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid image")
    return checker.check(img, pose_id)

@app.get("/preview")
def preview():
    path = os.path.join(os.path.dirname(__file__), "preview.html")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="preview.html not found")
    return FileResponse(path, media_type="text/html")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)