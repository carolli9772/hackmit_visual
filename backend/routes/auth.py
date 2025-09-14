from fastapi import APIRouter, HTTPException
from sqlmodel import Session
import requests, os
from pydantic import BaseModel
from datetime import timedelta

from backend.app.database import engine
from backend.app.crud import get_user_by_email, create_user
from backend.app.auth_utils import (
    create_access_token,
    verify_password,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")

class GoogleToken(BaseModel):
    id_token: str

@router.post("/register")
async def register(email: str, password: str, name: str = ""):
    with Session(engine) as session:
        if get_user_by_email(session, email):
            raise HTTPException(status_code=400, detail="Email already exists")
    user = create_user(email=email, password=password, name=name)
    token = create_access_token({"sub": email}, expires_delta=timedelta(hours=1))
    return {"access_token": token, "user": {"email": user.email, "name": user.name, "id": user.id}}

@router.post("/login")
async def login(email: str, password: str):
    with Session(engine) as s:
        user = get_user_by_email(s, email)
        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": email}, expires_delta=timedelta(hours=1))
    return {"access_token": token, "user": {"email": user.email, "name": user.name, "id": user.id}}

@router.post("/google")
def google_login(payload: GoogleToken):
    resp = requests.get("https://oauth2.googleapis.com/tokeninfo", params={"id_token": payload.id_token})
    if resp.status_code != 200:
        raise HTTPException(status_code=400, detail="Invalid Google token")

    data = resp.json()
    if data.get("aud") != GOOGLE_CLIENT_ID:
        raise HTTPException(status_code=400, detail="Invalid audience")

    email = data.get("email")
    name = data.get("name", "")
    picture = data.get("picture", "")

    with Session(engine) as session:
        user = get_user_by_email(session, email)
        if not user:
            # Random password for Google users
            user = create_user(email=email, password=os.urandom(16).hex(), name=name)

        token = create_access_token({"sub": email}, expires_delta=timedelta(hours=1))
        return {"access_token": token, "user": {"email": user.email, "name": user.name, "id": user.id, "picture": picture}}
