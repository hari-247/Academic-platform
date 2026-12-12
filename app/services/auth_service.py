from __future__ import annotations

from datetime import datetime, timedelta
import os
from typing import Any

from jose import JWTError, jwt
from passlib.context import CryptContext
from pymongo.database import Database

# NOTE:
# bcrypt backend compatibility can break on some local environments
# (passlib + bcrypt package mismatch). Use PBKDF2-SHA256 for stable hashing.
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

SECRET_KEY = os.environ.get("ACADEMIC_JWT_SECRET", "")
if len(SECRET_KEY) < 32:
    raise RuntimeError("Set ACADEMIC_JWT_SECRET to a locally generated secret of at least 32 characters.")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACADEMIC_JWT_EXPIRE_MINUTES", "180"))


def _normalize_password(text: str) -> str:
    encoded = text.encode("utf-8", "ignore")
    if len(encoded) <= 72:
        return text
    trimmed = encoded[:72]
    return trimmed.decode("utf-8", "ignore")


def get_password_hash(plain_password: str) -> str:
    normalized = _normalize_password(plain_password)
    return pwd_context.hash(normalized)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    if not hashed_password:
        return False
    normalized = _normalize_password(plain_password)
    return pwd_context.verify(normalized, hashed_password)


def create_access_token(subject: str, role: str) -> str:
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": subject, "role": role, "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict[str, str] | None:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return {"sub": payload.get("sub", ""), "role": payload.get("role", "")}
    except JWTError:
        return None


def find_user_by_username(db: Database, username: str) -> tuple[str, dict[str, Any] | None]:
    user = db.students.find_one({"username": username})
    if user:
        return "student", user
    user = db.staff_users.find_one({"username": username})
    if user:
        return "staff", user
    return "", None


def authenticate(db: Database, username: str, password: str) -> tuple[str | None, str | None]:
    role, user = find_user_by_username(db, username)
    if not user or not role:
        return None, None
    hashed = user.get("password_hash", "")
    if verify_password(password, hashed):
        return role, str(user["_id"])
    return None, None
