import os
import logging
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, create_engine, select
from .auth import engine, create_access_token, verify_password, get_password_hash, get_user_by_email, get_current_user
from .crud import init_db, create_user, create_project, update_project_video_path
from .models import User, Project
from .audio_processor import generate_wallpaper_video
import aiofiles
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Synesthesia Hack Backend")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # Add your frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ensure DB
init_db()

MEDIA_DIR = Path("./media")
AUDIO_DIR = MEDIA_DIR / "audios"
VIDEO_DIR = MEDIA_DIR / "videos"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
VIDEO_DIR.mkdir(parents=True, exist_ok=True)

@app.post("/api/auth/register")
async def register(email: str, password: str, name: str = ""):
    try:
        with Session(engine) as session:
            if get_user_by_email(session, email):
                raise HTTPException(400, "Email exists")
        user = create_user(email=email, password=password, name=name)
        token = create_access_token({"sub": email})
        return {"access_token": token, "user": {"email": user.email, "name": user.name, "id": user.id}}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(500, "Registration failed")

@app.post("/api/auth/login")
async def login(email: str, password: str):
    try:
        with Session(engine) as s:
            user = get_user_by_email(s, email)
            if not user or not verify_password(password, user.hashed_password):
                raise HTTPException(401, "Invalid credentials")
        token = create_access_token({"sub": email})
        return {"access_token": token, "user": {"email": user.email, "name": user.name, "id": user.id}}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(500, "Login failed")

@app.post("/api/projects/upload")
async def upload_audio(file: UploadFile = File(...), current_user: User = Depends(get_current_user)):
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(400, "No file provided")
            
        ext = Path(file.filename).suffix.lower()
        if ext not in [".mp3", ".wav", ".m4a", ".flac", ".ogg"]:
            raise HTTPException(400, f"Unsupported file type: {ext}")
        
        # Check file size (limit to 50MB)
        contents = await file.read()
        if len(contents) > 50 * 1024 * 1024:  # 50MB
            raise HTTPException(400, "File too large (max 50MB)")
        
        # Save file
        timestamp = int(os.times().elapsed * 1000)  # More reliable than times()[4]
        out_path = AUDIO_DIR / f"{current_user.id}_{timestamp}{ext}"
        
        async with aiofiles.open(out_path, 'wb') as f:
            await f.write(contents)
        
        # Verify file was saved
        if not out_path.exists() or out_path.stat().st_size == 0:
            raise HTTPException(500, "File upload failed")
        
        proj = create_project(current_user.id, str(out_path))
        logger.info(f"Audio uploaded: {out_path} (project {proj.id})")
        
        return {"project_id": proj.id, "audio_path": str(out_path)}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(500, f"Upload failed: {str(e)}")

@app.post("/api/projects/generate/{project_id}")
async def generate_project(project_id: int, background_tasks: BackgroundTasks, current_user: User = Depends(get_current_user)):
    try:
        # find project
        with Session(engine) as s:
            proj = s.get(Project, project_id)
            if not proj or proj.user_id != current_user.id:
                raise HTTPException(404, "Project not found")
        
        # Verify audio file exists
        audio_path = Path(proj.audio_path)
        if not audio_path.exists():
            raise HTTPException(404, "Audio file not found")
        
        # run generation (synchronously for now)
        out_video = VIDEO_DIR / f"proj_{project_id}.mp4"
        
        logger.info(f"Starting video generation for project {project_id}")
        
        try:
            generate_wallpaper_video(str(audio_path), str(out_video))
        except Exception as e:
            logger.error(f"Generation failed for project {project_id}: {e}")
            raise HTTPException(500, f"Generation failed: {str(e)}")
        
        # Verify video was created
        if not out_video.exists() or out_video.stat().st_size == 0:
            raise HTTPException(500, "Video generation produced empty file")
        
        update_project_video_path(project_id, str(out_video))
        logger.info(f"Video generation completed for project {project_id}")
        
        return {"project_id": project_id, "video_path": str(out_video)}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Generation error for project {project_id}: {e}")
        raise HTTPException(500, f"Generation failed: {str(e)}")

@app.get("/api/projects/{project_id}/video")
def get_project_video(project_id: int, current_user: User = Depends(get_current_user)):
    try:
        with Session(engine) as s:
            proj = s.get(Project, project_id)
            if not proj or proj.user_id != current_user.id or not proj.video_path:
                raise HTTPException(404, "Video not found")
        
        video_path = Path(proj.video_path)
        if not video_path.exists():
            raise HTTPException(404, "Video file not found on disk")
        
        return FileResponse(
            proj.video_path, 
            media_type="video/mp4", 
            filename=f"synesthesia_{project_id}.mp4"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Video retrieval error: {e}")
        raise HTTPException(500, "Failed to retrieve video")

@app.get("/api/profile")
def get_profile(current_user: User = Depends(get_current_user)):
    try:
        with Session(engine) as s:
            projects = s.exec(
                select(Project).where(Project.user_id == current_user.id)
                .order_by(Project.created_at.desc())
            ).all()
            data = [{
                "id": p.id, 
                "title": p.title, 
                "video_path": p.video_path, 
                "audio_path": p.audio_path
            } for p in projects]
        
        return {
            "user": {
                "email": current_user.email, 
                "name": current_user.name, 
                "bio": current_user.bio
            }, 
            "projects": data
        }
    except Exception as e:
        logger.error(f"Profile retrieval error: {e}")
        raise HTTPException(500, "Failed to retrieve profile")

@app.get("/health")
async def health_check():
    return {"status": "ok"}