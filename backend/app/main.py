import os
import requests
from pathlib import Path
import aiofiles

from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlmodel import Session, select
from dotenv import load_dotenv

load_dotenv()

import os
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")

from .auth import (
    engine,
    create_access_token,
    verify_password,
    get_password_hash,
    get_user_by_email,
    get_current_user,
)
from .crud import init_db, create_user, create_project, update_project_video_path
from .models import User, Project
from .audio_processor import generate_wallpaper_video

# --------------------------
# App setup
# --------------------------
app = FastAPI(title="Synesthesia Hack Backend")

# Enable CORS for frontend origins
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # allow GET, POST, OPTIONS, etc.
    allow_headers=["*"],
)

# Ensure DB exists
init_db()

MEDIA_DIR = Path("./media")
AUDIO_DIR = MEDIA_DIR / "audios"
VIDEO_DIR = MEDIA_DIR / "videos"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
VIDEO_DIR.mkdir(parents=True, exist_ok=True)

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")  # from backend/.env

# --------------------------
# Models
# --------------------------
class GoogleToken(BaseModel):
    id_token: str

# --------------------------
# Auth endpoints
# --------------------------
@app.post("/api/auth/register")
async def register(email: str, password: str, name: str = ""):
    with Session(engine) as session:
        if get_user_by_email(session, email):
            raise HTTPException(400, "Email exists")
    user = create_user(email=email, password=password, name=name)
    token = create_access_token({"sub": email})
    return {
        "access_token": token,
        "user": {"email": user.email, "name": user.name, "id": user.id},
    }


@app.post("/api/auth/login")
async def login(email: str, password: str):
    with Session(engine) as s:
        user = get_user_by_email(s, email)
        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(401, "Invalid credentials")
    token = create_access_token({"sub": email})
    return {
        "access_token": token,
        "user": {"email": user.email, "name": user.name, "id": user.id},
    }


@app.post("/api/auth/google")
def google_login(payload: GoogleToken):
    id_token = payload.id_token

    # Verify ID token with Google
    resp = requests.get(
        "https://oauth2.googleapis.com/tokeninfo",
        params={"id_token": id_token},
    )
    if resp.status_code != 200:
        raise HTTPException(status_code=400, detail="Invalid Google token")

    data = resp.json()

    print("GOOGLE_CLIENT_ID:", GOOGLE_CLIENT_ID)
    print("Google data aud:", data.get("aud"))

    # Check that token was issued for our app
    if data.get("aud") != GOOGLE_CLIENT_ID:
        raise HTTPException(status_code=400, detail="Invalid audience")

    email = data.get("email")
    name = data.get("name", "")
    picture = data.get("picture", "")

    # Get or create user
    with Session(engine) as session:
        user = get_user_by_email(session, email)
        if not user:
            # Random password since this user authenticates via Google only
            user = create_user(email=email, password=os.urandom(16).hex(), name=name)

        token = create_access_token({"sub": email})
        return {
            "access_token": token,
            "user": {
                "email": user.email,
                "name": user.name,
                "id": user.id,
                "picture": picture,
            },
        }

# --------------------------
# Project endpoints
# --------------------------
@app.post("/api/projects/upload")
async def upload_audio(
    file: UploadFile = File(...), current_user: User = Depends(get_current_user)
):
    # Save audio to disk
    ext = Path(file.filename).suffix.lower()
    if ext not in [".mp3", ".wav", ".m4a", ".flac", ".ogg"]:
        raise HTTPException(400, "Unsupported file type")

    out_path = AUDIO_DIR / f"{current_user.id}_{int(os.times()[4] * 1000)}{ext}"
    async with aiofiles.open(out_path, "wb") as f:
        contents = await file.read()
        await f.write(contents)

    proj = create_project(current_user.id, str(out_path))
    return {"project_id": proj.id, "audio_path": str(out_path)}


@app.post("/api/projects/generate/{project_id}")
async def generate_project(
    project_id: int,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
):
    # Find project
    with Session(engine) as s:
        proj = s.get(Project, project_id)
        if not proj or proj.user_id != current_user.id:
            raise HTTPException(404, "Project not found")

    # Generate video
    audio_path = proj.audio_path
    out_video = VIDEO_DIR / f"proj_{project_id}.mp4"
    try:
        generate_wallpaper_video(audio_path, str(out_video))
    except Exception as e:
        raise HTTPException(500, f"Generation failed: {e}")

    update_project_video_path(project_id, str(out_video))
    return {"project_id": project_id, "video_path": str(out_video)}


@app.get("/api/projects/{project_id}/video")
def get_project_video(
    project_id: int, current_user: User = Depends(get_current_user)
):
    with Session(engine) as s:
        proj = s.get(Project, project_id)
        if not proj or proj.user_id != current_user.id or not proj.video_path:
            raise HTTPException(404, "Video not found")

    return FileResponse(
        proj.video_path,
        media_type="video/mp4",
        filename=Path(proj.video_path).name,
    )

# --------------------------
# Profile endpoint
# --------------------------
@app.get("/api/profile")
def get_profile(current_user: User = Depends(get_current_user)):
    with Session(engine) as s:
        projects = s.exec(
            select(Project)
            .where(Project.user_id == current_user.id)
            .order_by(Project.created_at.desc())
        ).all()
        data = [
            {
                "id": p.id,
                "title": p.title,
                "video_path": p.video_path,
                "audio_path": p.audio_path,
            }
            for p in projects
        ]

    return {
        "user": {
            "email": current_user.email,
            "name": current_user.name,
            "bio": current_user.bio,
        },
        "projects": data,
    }

