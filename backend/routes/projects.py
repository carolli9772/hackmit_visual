from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Request
from sqlmodel import Session, select
from pathlib import Path
import aiofiles, os, asyncio
from concurrent.futures import ThreadPoolExecutor
import boto3

from backend.app.database import engine
from backend.app.auth_utils import get_current_user
from backend.app.crud import create_project, update_project_video_path
from backend.app.models import User, Project
from backend.app.audio_processor import generate_wallpaper_video
from backend.app.aws_utils import upload_file_to_s3  

router = APIRouter()

BUCKET_NAME = "hackmitvisual"
s3 = boto3.client("s3")
executor = ThreadPoolExecutor(max_workers=2)

# We'll receive the manager instance from main.py
manager = None

def set_connection_manager(connection_manager):
    """Set the WebSocket connection manager from main.py"""
    global manager
    manager = connection_manager

def download_from_s3(s3_url: str, local_path: str):
    """Download an S3 file (given by URL) to a local path."""
    try:
        key = s3_url.split(".com/")[1]  # ✅ correct key extraction
        s3.download_file(BUCKET_NAME, key, local_path)
        return local_path
    except Exception as e:
        raise RuntimeError(f"Failed to download from S3: {e}")

@router.post("/upload")
async def upload_audio(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    ext = Path(file.filename).suffix.lower()
    if ext not in [".mp3", ".wav", ".m4a", ".flac", ".ogg"]:
        raise HTTPException(400, "Unsupported file type")

    temp_path = f"/tmp/{current_user.id}_{int(os.times()[4] * 1000)}{ext}"
    async with aiofiles.open(temp_path, "wb") as f:
        await f.write(await file.read())

    key = f"users/{current_user.id}/audios/{Path(temp_path).name}"
    s3_url = upload_file_to_s3(temp_path, BUCKET_NAME, key)

    proj = create_project(current_user.id, s3_url)
    return {"project_id": proj.id, "audio_path": s3_url}


@router.post("/generate/{project_id}")
async def generate_project(
    project_id: int,
    current_user: User = Depends(get_current_user)
):
    with Session(engine) as s:
        proj = s.get(Project, project_id)
        if not proj or proj.user_id != current_user.id:
            raise HTTPException(404, "Project not found")

    # ✅ preserve original extension
    ext = Path(proj.audio_path).suffix
    temp_audio = f"/tmp/proj_{project_id}{ext}"
    download_from_s3(proj.audio_path, temp_audio)

    temp_video = f"/tmp/proj_{project_id}.mp4"
    try:
        generate_wallpaper_video(temp_audio, temp_video)
    except Exception as e:
        raise HTTPException(500, f"Generation failed: {e}")

    video_key = f"users/{current_user.id}/videos/proj_{project_id}.mp4"
    s3.upload_file(temp_video, BUCKET_NAME, video_key)
    video_url = f"https://{BUCKET_NAME}.s3.amazonaws.com/{video_key}"

    update_project_video_path(project_id, video_url)

    # ✅ safe cleanup
    for f in [temp_audio, temp_video]:
        try:
            os.remove(f)
        except FileNotFoundError:
            pass

    return {"project_id": project_id, "video_path": video_url}


@router.get("/{project_id}/video")
def get_project_video(project_id: int, current_user: User = Depends(get_current_user)):
    with Session(engine) as s:
        proj = s.get(Project, project_id)
        if not proj or proj.user_id != current_user.id or not proj.video_path:
            raise HTTPException(404, "Video not found")

    # ✅ extract key properly from S3 URL
    key = proj.video_path.split(".com/")[1]

    try:
        url = s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": BUCKET_NAME, "Key": key},
            ExpiresIn=3600
        )
        return {"url": url}
    except Exception as e:
        raise HTTPException(500, f"Could not generate presigned URL: {e}")
    
@router.put("/{project_id}")
def update_project(
    project_id: int,
    data: dict,
    current_user: User = Depends(get_current_user),
):
    with Session(engine) as s:
        project = s.get(Project, project_id)

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        if project.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized")

        # Update only allowed fields
        if "title" in data:
            project.title = data["title"]
        if "isPublic" in data:
            project.is_public = data["isPublic"]

        s.add(project)
        s.commit()
        s.refresh(project)

        return {
            "id": project.id,
            "title": project.title,
            "video_path": project.video_path,
            "audio_path": project.audio_path,
            "isPublic": project.is_public,
        }
@router.get("/projects/explore")
def explore_art(request: Request):
    with Session(engine) as s:
        projects = s.exec(select(Project).where(Project.is_public == True).order_by(Project.created_at.desc())).all()
        return [
            {
                "id": p.id,
                "title": p.title,
                "video_path": get_media_url(request, p.video_path),  # <-- absolute URL
                "user_id": p.user_id,
            }
            for p in projects
        ]
