from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from typing import Any

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pymongo.database import Database

from ..database import get_db
from ..schemas import PreCatSubmitRequest, RecommendationFromFeedbackRequest
from ..services.recommendation_service import build_precat_recommendation
from ..services.auth_service import decode_access_token


def _to_object_id(value: str, name: str) -> ObjectId:
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        raise HTTPException(status_code=400, detail=f"Invalid {name}")


def _try_object_id(value: str) -> ObjectId | None:
    try:
        return ObjectId(value)
    except Exception:
        return None


bearer_scheme = HTTPBearer()


def _get_current_student(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Database = Depends(get_db),
) -> dict[str, Any]:
    payload = decode_access_token(credentials.credentials)
    if not payload or payload.get("role") != "student":
        raise HTTPException(status_code=401, detail="Invalid student token")
    student_id = payload.get("sub", "")
    student_oid = _try_object_id(student_id)
    if not student_oid:
        raise HTTPException(status_code=401, detail="Invalid student id")
    student = db.students.find_one({"_id": student_oid})
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


router = APIRouter(prefix="/student", tags=["student"])


def _serialize_question(question: dict[str, Any]) -> dict[str, Any]:
    return {
        "question_id": str(question["_id"]),
        "question_index": question["question_index"],
        "question_text": question["question_text"],
        "options": question["options"],
        "co": question.get("co"),
        "unit": question.get("unit"),
        "bloom_level": question.get("bloom_level"),
    }


@router.get("/precat/{session_id}")
def get_precat_paper(session_id: str, db: Database = Depends(get_db)) -> dict[str, Any]:
    session = db.precat_sessions.find_one({"_id": _to_object_id(session_id, "session_id")})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    questions = list(
        db.precat_questions.find({"session_id": session["_id"]}).sort("question_index", 1)
    )
    return {
        "session_id": str(session["_id"]),
        "cycle": session.get("cycle"),
        "questions": [_serialize_question(q) for q in questions],
    }


@router.get("/me")
def get_me(db: Database = Depends(get_db)) -> dict[str, Any]:
    # Return default student for development
    student = db.students.find_one()
    if not student:
        raise HTTPException(status_code=404, detail="No students found in database")
    return {
        "id": str(student["_id"]),
        "roll_no": student.get("roll_no"),
        "name": student.get("name"),
        "username": student.get("username"),
        "subject_id": str(student["subject_id"]) if student.get("subject_id") else None,
    }


@router.get("/precat/sessions")
def list_my_precat_sessions(
    cycle: str | None = None,
    db: Database = Depends(get_db),
) -> list[dict[str, Any]]:
    # Get first student for development
    student = db.students.find_one()
    if not student:
        return []
    
    filters: dict[str, Any] = {"student_id": student["_id"]}
    if cycle:
        filters["cycle"] = cycle.upper()
    rows = db.precat_sessions.find(filters).sort("_id", -1)
    return [
        {
            "session_id": str(r["_id"]),
            "subject_id": str(r.get("subject_id")) if r.get("subject_id") else None,
            "student_id": str(r.get("student_id")) if r.get("student_id") else None,
            "cycle": r.get("cycle"),
            "question_count": r.get("question_count", 0),
            "score": r.get("total_score", 0.0),
            "max_score": r.get("max_score", 0.0),
            "created_at": r.get("created_at"),
        }
        for r in rows
    ]


@router.post("/precat/{session_id}/submit")
def submit_precat(session_id: str, payload: PreCatSubmitRequest, db: Database = Depends(get_db)) -> dict[str, Any]:
    session = db.precat_sessions.find_one({"_id": _to_object_id(session_id, "session_id")})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    subject = db.subjects.find_one({"_id": session.get("subject_id")})
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    questions = list(db.precat_questions.find({"session_id": session["_id"]}))
    co_totals: dict[str, dict[str, float]] = defaultdict(lambda: {"correct": 0.0, "total": 0.0})
    total = 0.0
    for question in questions:
        qid = str(question["_id"])
        selected = payload.answers.get(qid)
        awarded = 1.0 if selected == question.get("correct_option") else 0.0
        total += awarded
        co = question.get("co", "CO1")
        co_totals[co]["correct"] += awarded
        co_totals[co]["total"] += 1.0
        db.precat_questions.update_one(
            {"_id": question["_id"]},
            {"$set": {"selected_option": selected, "awarded_score": awarded}},
        )

    weak_cos: list[str] = []
    for co, agg in co_totals.items():
        pct = 100.0 * agg["correct"] / max(agg["total"], 1.0)
        if pct < 60.0:
            weak_cos.append(co)

    feedback_lines = [
        "## Diagnostic Feedback",
        f"- Score: {total:.1f}/{session.get('max_score', len(questions)):.1f}",
        "- Focus on low-performing COs and practice mixed-difficulty problems.",
        *[f"- Weak: {co}" for co in weak_cos],
    ]
    feedback_md = "\n".join(feedback_lines)

    rec_md, videos = build_precat_recommendation(weak_cos, subject.get("title", ""), session.get("cycle", ""))
    recommendation_doc = {
        "subject_id": session.get("subject_id"),
        "student_id": session.get("student_id"),
        "cycle": session.get("cycle"),
        "pre_cat_session_id": session["_id"],
        "source_feedback": feedback_md,
        "recommendation_md": rec_md,
        "videos_json": videos,
        "created_at": datetime.utcnow(),
    }
    db.recommendations.insert_one(recommendation_doc)

    db.precat_sessions.update_one(
        {"_id": session["_id"]},
        {
            "$set": {
                "total_score": total,
                "weak_cos": weak_cos,
                "feedback_md": feedback_md,
            }
        },
    )

    return {
        "total_score": total,
        "max_score": session.get("max_score", len(questions)),
        "feedback_md": feedback_md,
        "recommendation_md": rec_md,
        "videos": videos,
    }


@router.post("/recommendation/from-feedback")
def recommendation_from_feedback(
    payload: RecommendationFromFeedbackRequest,
    db: Database = Depends(get_db),
) -> dict[str, Any]:
    # Get first student for development
    student = db.students.find_one()
    if not student:
        raise HTTPException(status_code=404, detail="No students found in database")
    
    subject_oid = _to_object_id(payload.subject_id, "subject_id")
    subject = db.subjects.find_one({"_id": subject_oid})
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    weak_cos = [co.strip().upper() for co in payload.weak_cos if co and co.strip()]
    if not weak_cos:
        weak_cos = ["CO1", "CO2"]

    rec_md, videos = build_precat_recommendation(weak_cos, subject.get("title", ""), payload.cycle.upper())
    recommendation_doc = {
        "subject_id": subject_oid,
        "student_id": student["_id"],
        "cycle": payload.cycle.upper(),
        "pre_cat_session_id": None,
        "source_feedback": payload.feedback or "Manual feedback input",
        "recommendation_md": rec_md,
        "videos_json": videos,
        "created_at": datetime.utcnow(),
    }
    result = db.recommendations.insert_one(recommendation_doc)

    return {
        "recommendation_id": str(result.inserted_id),
        "recommendation_md": rec_md,
        "videos": videos,
    }


@router.get("/{student_id}/dashboard/{subject_id}")
def get_student_dashboard(student_id: str, subject_id: str, db: Database = Depends(get_db)) -> dict[str, Any]:
    student_oid = _to_object_id(student_id, "student_id")
    subject_oid = _to_object_id(subject_id, "subject_id")
    recs = list(
        db.recommendations
        .find({"student_id": student_oid, "subject_id": subject_oid})
        .sort("_id", -1)
    )
    risks = list(
        db.risk_analyses
        .find({"student_id": student_oid, "subject_id": subject_oid})
        .sort("_id", -1)
    )
    roadmap = db.semester_roadmaps.find_one(
        {"student_id": student_oid, "subject_id": subject_oid}, sort=[("_id", -1)]
    )
    return {
        "recommendations": [
            {"cycle": r.get("cycle"), "recommendation_md": r.get("recommendation_md"), "videos": r.get("videos_json", [])}
            for r in recs
        ],
        "risk_analysis": [
            {"cycle": r.get("cycle"), "status": r.get("status"), "details_md": r.get("details_md")}
            for r in risks
        ],
        "semester_roadmap": roadmap.get("roadmap_md") if roadmap else "",
    }
