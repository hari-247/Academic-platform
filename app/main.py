from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import ensure_indexes, get_db
from .routers.auth import router as auth_router
from .routers.staff import router as staff_router
from .routers.student import router as student_router
from .services.seed_service import seed_demo_data

ensure_indexes()
if os.getenv("ACADEMIC_SEED_DEMO") == "1":
    seed_demo_data(get_db())

app = FastAPI(
    title="Academic Performance Platform API",
    description="POC backend for Pre-CAT, CAT tracking, risk analysis, and roadmap generation.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
        "http://localhost:8081",
        "http://127.0.0.1:8081",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(staff_router)
app.include_router(student_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
