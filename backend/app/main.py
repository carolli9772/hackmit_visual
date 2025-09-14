import os
import requests
from pathlib import Path
import aiofiles
import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import Dict
import boto3

from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlmodel import Session, select
from dotenv import load_dotenv

load_dotenv()

import os
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")

from .database import engine
from .auth_utils import (
    create_access_token,
    verify_password,
    get_password_hash,
    get_user_by_email,
    get_current_user,
)
from .aws_utils import upload_file_to_s3, generate_presigned_url
from .crud import init_db, create_user, create_project, update_project_video_path
from .models import User, Project
from .audio_processor import generate_wallpaper_video

# --------------------------
# App setup
# --------------------------
app = FastAPI(title="Synesthesia Hack Backend")

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, project_id: str):
        await websocket.accept()
        self.active_connections[project_id] = websocket

    def disconnect(self, project_id: str):
        if project_id in self.active_connections:
            del self.active_connections[project_id]

    async def send_progress(self, project_id: str, progress: float):
        if project_id in self.active_connections:
            try:
                await self.active_connections[project_id].send_json({
                    "type": "progress",
                    "progress": progress * 100  # Convert to percentage
                })
            except:
                # Connection closed, remove it
                self.disconnect(project_id)

manager = ConnectionManager()
executor = ThreadPoolExecutor(max_workers=2)  # Limit concurrent video generations

# S3 download helper function
def download_from_s3(s3_url: str, local_path: str):
    """Download an S3 file (given by URL) to a local path with optimized settings."""
    try:
        key = s3_url.split(".com/")[1]  # Extract key from URL

        # Optimized S3 client configuration
        from botocore.config import Config
        config = Config(
            region_name='us-east-1',  # Adjust to your bucket region
            retries={'max_attempts': 3, 'mode': 'adaptive'},
            max_pool_connections=50
        )
        s3_client = boto3.client("s3", config=config)

        # Use optimized transfer configuration
        from boto3.s3.transfer import TransferConfig
        transfer_config = TransferConfig(
            multipart_threshold=1024 * 25,  # 25MB
            max_concurrency=10,
            multipart_chunksize=1024 * 25,
            use_threads=True
        )

        s3_client.download_file(BUCKET_NAME, key, local_path, Config=transfer_config)
        return local_path
    except Exception as e:
        raise RuntimeError(f"Failed to download from S3: {e}")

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

# S3 Configuration
BUCKET_NAME = "hackmitvisual"
s3 = boto3.client("s3")

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")  # from backend/.env

# --------------------------
# Models
# --------------------------
class GoogleToken(BaseModel):
    id_token: str

class ProfileUpdate(BaseModel):
    name: str
    email: str
    bio: str | None = None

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
    # Validate file type
    ext = Path(file.filename).suffix.lower()
    if ext not in [".mp3", ".wav", ".m4a", ".flac", ".ogg"]:
        raise HTTPException(400, "Unsupported file type")

    # Save to temporary file first
    temp_path = f"/tmp/{current_user.id}_{int(os.times()[4] * 1000)}{ext}"
    async with aiofiles.open(temp_path, "wb") as f:
        contents = await file.read()
        await f.write(contents)

    # Upload to S3
    key = f"users/{current_user.id}/audios/{Path(temp_path).name}"
    s3_url = upload_file_to_s3(temp_path, BUCKET_NAME, key)

    # Clean up temp file
    os.remove(temp_path)

    proj = create_project(current_user.id, s3_url)
    return {"project_id": proj.id, "audio_path": s3_url}

@app.websocket("/ws/progress/{project_id}")
async def websocket_progress(websocket: WebSocket, project_id: str):
    await manager.connect(websocket, project_id)
    try:
        while True:
            # Keep connection alive
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        manager.disconnect(project_id)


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

    # Download audio from S3 to temporary file
    ext = Path(proj.audio_path).suffix
    temp_audio = f"/tmp/proj_{project_id}{ext}"
    temp_video = f"/tmp/proj_{project_id}.mp4"

    try:
        download_from_s3(proj.audio_path, temp_audio)

        # Create progress callback for WebSocket updates
        async def progress_callback(progress: float):
            await manager.send_progress(str(project_id), progress)

        # Run video generation in thread pool with progress updates
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            executor,
            lambda: generate_wallpaper_video(
                temp_audio,
                temp_video,
                progress_callback=lambda p: asyncio.run_coroutine_threadsafe(
                    progress_callback(p), loop
                ).result() if p else None
            )
        )

        # Upload video to S3
        video_key = f"users/{current_user.id}/videos/proj_{project_id}.mp4"
        s3_video_url = upload_file_to_s3(temp_video, BUCKET_NAME, video_key)

        # Send completion
        await manager.send_progress(str(project_id), 1.0)

        # Clean up temp files
        for temp_file in [temp_audio, temp_video]:
            try:
                os.remove(temp_file)
            except FileNotFoundError:
                pass

    except Exception as e:
        # Clean up temp files on error
        for temp_file in [temp_audio, temp_video]:
            try:
                os.remove(temp_file)
            except FileNotFoundError:
                pass

        # Send error via WebSocket
        if str(project_id) in manager.active_connections:
            try:
                await manager.active_connections[str(project_id)].send_json({
                    "type": "error",
                    "message": str(e)
                })
            except:
                pass
        raise HTTPException(500, f"Generation failed: {e}")

    update_project_video_path(project_id, s3_video_url)
    return {"project_id": project_id, "video_path": s3_video_url}


@app.get("/api/projects/{project_id}/video")
def get_project_video(
    project_id: int, current_user: User = Depends(get_current_user)
):
    with Session(engine) as s:
        proj = s.get(Project, project_id)
        if not proj or proj.user_id != current_user.id or not proj.video_path:
            raise HTTPException(404, "Video not found")

    # Extract key from S3 URL
    try:
        key = proj.video_path.split(".com/")[1]
        presigned_url = generate_presigned_url(BUCKET_NAME, key, expires=3600)
        return {"url": presigned_url}
    except Exception as e:
        raise HTTPException(500, f"Could not generate presigned URL: {e}")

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

        project_data = []
        for p in projects:
            # Generate presigned video URL if video exists
            video_url = None
            if p.video_path:
                try:
                    key = p.video_path.split(f"{BUCKET_NAME}.s3.amazonaws.com/")[-1]
                    video_url = generate_presigned_url(BUCKET_NAME, key)
                except Exception as e:
                    print("Presigned URL error:", e)

            project_data.append({
                "id": p.id,
                "title": p.title,
                "video_path": p.video_path,  # Raw S3 URL stored in DB
                "video_url": video_url,      # Presigned URL for frontend
                "audio_path": p.audio_path,
            })

    return {
        "user": {
            "email": current_user.email,
            "name": current_user.name,
            "bio": current_user.bio,
        },
        "projects": project_data,
    }

@app.put("/api/profile")
def update_profile(update: ProfileUpdate, current_user: User = Depends(get_current_user)):
    with Session(engine) as session:
        user = session.get(User, current_user.id)
        if not user:
            raise HTTPException(404, "User not found")

        user.name = update.name
        user.email = update.email
        user.bio = update.bio

        session.add(user)
        session.commit()
        session.refresh(user)

        return {"user": user}

