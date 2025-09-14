from sqlmodel import Session, select, SQLModel
from .models import User, Project
from .auth_utils import get_password_hash
from backend.app.database import engine

def init_db():
    SQLModel.metadata.create_all(engine)

def create_user(email: str, password: str, name: str):
    user = User(email=email, hashed_password=get_password_hash(password), name=name)
    with Session(engine) as s:
        s.add(user); s.commit(); s.refresh(user)
        return user

def create_project(user_id: int, audio_path: str):
    proj = Project(user_id=user_id, audio_path=audio_path)
    with Session(engine) as s:
        s.add(proj); s.commit(); s.refresh(proj)
        return proj

def update_project_video_path(project_id: int, video_path: str):
    with Session(engine) as s:
        p = s.get(Project, project_id)
        if not p: return None
        p.video_path = video_path
        s.add(p); s.commit(); s.refresh(p)
        return p
    
def get_user_by_email(session: Session, email: str):
    """
    Look up a user by their email. Returns User object or None.
    """
    statement = select(User).where(User.email == email)
    result = session.exec(statement).first()
    return result