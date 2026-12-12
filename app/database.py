from __future__ import annotations

import os
from pymongo import MongoClient
from pymongo.database import Database

MONGO_URI = os.getenv("ACADEMIC_MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("ACADEMIC_DB_NAME", "academic_platform")

_client = MongoClient(MONGO_URI)
_db = _client[DB_NAME]


def get_db() -> Database:
    return _db


def ensure_indexes() -> None:
    _db.subjects.create_index("code", unique=True)
    _db.students.create_index("roll_no", unique=True)
    _db.students.create_index("username")
    _db.staff_users.create_index("username", unique=True)
    _db.precat_sessions.create_index([
        ("subject_id", 1),
        ("student_id", 1),
        ("cycle", 1),
    ])
    _db.precat_questions.create_index([
        ("session_id", 1),
        ("question_index", 1),
    ])
    _db.recommendations.create_index([
        ("student_id", 1),
        ("cycle", 1),
    ])
    _db.cat_marks.create_index([
        ("student_id", 1),
        ("cycle", 1),
    ])
    _db.risk_analyses.create_index([
        ("student_id", 1),
        ("cycle", 1),
    ])
    _db.semester_roadmaps.create_index([
        ("student_id", 1),
        ("subject_id", 1),
    ])
