from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from backend.app.crud import init_db
from backend.routes import auth, projects
from backend.app.database import engine
from backend.app.auth_utils import get_current_user
from backend.app.models import User, Project
from sqlmodel import Session, select



app = FastAPI(title="Synesthesia Hack Backend")

@app.get("/api/profile")
def get_profile(current_user: User = Depends(get_current_user)):
    with Session(engine) as s:
        projects = s.exec(
            select(Project).where(Project.user_id == current_user.id).order_by(Project.created_at.desc())
        ).all()

    return {
        "user": {
            "email": current_user.email,
            "name": current_user.name,
            "bio": current_user.bio,
        },
        "projects": [
            {
                "id": p.id,
                "title": p.title,
                "video_path": p.video_path,
                "audio_path": p.audio_path,
            }
            for p in projects
        ],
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
