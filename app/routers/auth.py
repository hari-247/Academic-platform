from __future__ import annotations

import os
import hmac
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pymongo.database import Database

from ..database import get_db
from ..schemas import AuthLoginRequest, AuthResponse, StaffRegistrationRequest
from ..services.auth_service import (
    authenticate,
    create_access_token,
    get_password_hash,
)

router = APIRouter(prefix="/auth", tags=["auth"])
MASTER_KEY = os.environ.get("ACADEMIC_STAFF_INIT_KEY", "")


@router.post("/login", response_model=AuthResponse)
def login(payload: AuthLoginRequest, db: Database = Depends(get_db)) -> AuthResponse:
    role, user_id = authenticate(db, payload.username, payload.password)
    if not role or not user_id:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(subject=user_id, role=role)
    return AuthResponse(
        access_token=token,
        token_type="bearer",
        role=role,
        user_id=user_id,
    )


@router.post("/staff/register")
def register_staff(payload: StaffRegistrationRequest, db: Database = Depends(get_db)) -> dict[str, Any]:
    if len(MASTER_KEY) < 32:
        raise HTTPException(status_code=503, detail="Staff registration is not configured")
    if not hmac.compare_digest(payload.master_key.encode(), MASTER_KEY.encode()):
        raise HTTPException(status_code=401, detail="Master key mismatch")
    if db.staff_users.find_one({"username": payload.username}):
        raise HTTPException(status_code=400, detail="Username already exists")
    doc = {
        "username": payload.username,
        "name": payload.name,
        "password_hash": get_password_hash(payload.password),
        "subjects": payload.subjects,
        "created_at": datetime.utcnow(),
    }
    result = db.staff_users.insert_one(doc)
    return {"id": str(result.inserted_id)}
