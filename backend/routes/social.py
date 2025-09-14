from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from backend.app.database import engine
from backend.app.models import User, Friendship, Message
from backend.app.auth_utils import get_current_user
from backend.app.models import Project

router = APIRouter(prefix="/api/social", tags=["social"])

# Add a friend
@router.post("/friends/{friend_id}")
def add_friend(friend_id: int, current_user: User = Depends(get_current_user)):
    with Session(engine) as s:
        if friend_id == current_user.id:
            raise HTTPException(400, "You cannot friend yourself")
        existing = s.exec(
            select(Friendship).where(
                (Friendship.user_id == current_user.id) & (Friendship.friend_id == friend_id)
            )
        ).first()
        if existing:
            raise HTTPException(400, "Already friends")
        friendship = Friendship(user_id=current_user.id, friend_id=friend_id)
        s.add(friendship)
        s.commit()
        s.refresh(friendship)
        return friendship

# Get list of friends
@router.get("/friends")
def get_friends(current_user: User = Depends(get_current_user)):
    with Session(engine) as s:
        friends = s.exec(
            select(User).join(Friendship, Friendship.friend_id == User.id).where(Friendship.user_id == current_user.id)
        ).all()
        return [{"id": f.id, "name": f.name, "email": f.email} for f in friends]

# Send a message
@router.post("/messages/{receiver_id}")
def send_message(receiver_id: int, content: str, current_user: User = Depends(get_current_user)):
    with Session(engine) as s:
        msg = Message(sender_id=current_user.id, receiver_id=receiver_id, content=content)
        s.add(msg)
        s.commit()
        s.refresh(msg)
        return msg

# Get conversation with a friend
@router.get("/messages/{friend_id}")
def get_messages(friend_id: int, current_user: User = Depends(get_current_user)):
    with Session(engine) as s:
        msgs = s.exec(
            select(Message).where(
                ((Message.sender_id == current_user.id) & (Message.receiver_id == friend_id))
                | ((Message.sender_id == friend_id) & (Message.receiver_id == current_user.id))
            ).order_by(Message.created_at)
        ).all()
        return msgs

@router.get("/explore")
def explore_art():
    with Session(engine) as s:
        projects = s.exec(select(Project).order_by(Project.created_at.desc()).limit(20)).all()
        return [{"id": p.id, "title": p.title, "video_path": p.video_path, "user_id": p.user_id} for p in projects]
