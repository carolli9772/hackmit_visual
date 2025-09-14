from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.app.crud import init_db
from backend.routes import auth, projects
from backend.app.database import engine
from backend.app.auth_utils import get_current_user
from backend.app.models import User, Project
from backend.app.aws_utils import generate_presigned_url
from sqlmodel import Session, select
from pydantic import BaseModel

app = FastAPI(title="Synesthesia Hack Backend")

BUCKET_NAME = "hackmitvisual"  # your S3 bucket name

class ProfileUpdate(BaseModel):
    name: str
    email: str
    bio: str | None = None  # <-- music taste stored here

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
        # Presigned video URL
        video_url = None
        if p.video_path:
            try:
                # Extract key from stored S3 URL
                key = p.video_path.split(f"{BUCKET_NAME}.s3.amazonaws.com/")[-1]
                video_url = generate_presigned_url(BUCKET_NAME, key)
            except Exception as e:
                print("Presigned URL error:", e)

        project_data.append({
            "id": p.id,
            "title": p.title,
            "audio_path": p.audio_path,
            "video_path": p.video_path,  # raw S3 URL stored in DB
            "video_url": video_url       # presigned URL (usable in <video>)
        })

    return {
        "user": {
            "email": current_user.email,
            "name": current_user.name,
            "bio": current_user.bio,
        },
        "projects": project_data,
    }

# Enable CORS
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
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB
init_db()

# Register routers
app.include_router(auth.router) 
app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
