"""
routes/auth_routes.py
Registration + JWT login endpoints.
Uses werkzeug for password hashing (avoids passlib/bcrypt compatibility issues).
"""

from __future__ import annotations
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Header
from pydantic import BaseModel
from werkzeug.security import generate_password_hash, check_password_hash
from jose import jwt
from sqlalchemy.orm import Session

from database.db     import get_db
from database.models import User

router = APIRouter(prefix="/auth", tags=["Authentication"])

# ── config ─────────────────────────────────────────────────────────────────────
SECRET_KEY = "CHANGE_ME_IN_PRODUCTION_USE_ENV_VAR"
ALGORITHM  = "HS256"
TOKEN_TTL  = 60   # minutes


# ── schemas ────────────────────────────────────────────────────────────────────
class UserCreate(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type:   str = "bearer"


# ── helpers ────────────────────────────────────────────────────────────────────
def _hash(pw: str) -> str:
    return generate_password_hash(pw)

def _verify(plain: str, hashed: str) -> bool:
    return check_password_hash(hashed, plain)

def _make_token(username: str) -> str:
    exp = datetime.utcnow() + timedelta(minutes=TOKEN_TTL)
    return jwt.encode({"sub": username, "exp": exp}, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    token: str,
    db:    Session = Depends(get_db),
) -> User:
    credentials_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload  = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exc
    except Exception:
        raise credentials_exc

    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exc
    return user


# ── endpoints ──────────────────────────────────────────────────────────────────
@router.post("/register", status_code=201, summary="Register a new user")
def register(body: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == body.username).first():
        raise HTTPException(400, "Username already taken")
    user = User(username=body.username, password_hash=_hash(body.password))
    db.add(user)
    db.commit()
    return {"message": f"User '{body.username}' registered successfully"}


@router.post("/login", response_model=TokenResponse, summary="Login and receive JWT")
def login(body: UserCreate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == body.username).first()
    if not user or not _verify(body.password, user.password_hash):
        raise HTTPException(401, "Invalid credentials")
    return TokenResponse(access_token=_make_token(user.username))