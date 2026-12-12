from __future__ import annotations

from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pymongo.database import Database

from ..database import get_db
from ..schemas import (
    CatMarksCreate,
    PreCatGenerateRequest,
    RiskComputeRequest,
    RoadmapRequest,
    StudentCreate,
    SubjectCreate,
)
from ..services.auth_service import get_password_hash
from ..services.auth_service import decode_access_token
from ..services.qp_service import generate_precat_mcqs
from ..services.risk_service import (
    build_8_factor_payload,
    build_risk_markdown,
    cat_cycle_split_ok,
    compute_risk_status,
)
from ..services.roadmap_service import generate_semester_roadmap

def _read_table_file(file: UploadFile) -> pd.DataFrame:
    ...


def _to_object_id(value: str, name: str) -> ObjectId:
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        raise HTTPException(status_code=400, detail=f"Invalid {name}")


def _serialize_subject(doc: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": str(doc["_id"]),
        "code": doc["code"],
        "title": doc["title"],
        "metadata_json": doc.get("metadata_json", {}),
        "created_at": doc.get("created_at"),
    }


def _serialize_student(doc: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": str(doc["_id"]),
        "roll_no": doc.get("roll_no"),
        "name": doc.get("name"),
        "username": doc.get("username"),
        "subject_id": str(doc["subject_id"]) if doc.get("subject_id") else None,
        "created_at": doc.get("created_at"),
    }


def _resolve_filters(subject_id: str | None = None, cycle: str | None = None) -> dict[str, Any]:
    filters: dict[str, Any] = {}
    if subject_id:
        filters["subject_id"] = _to_object_id(subject_id, "subject_id")
    if cycle:
        filters["cycle"] = cycle.upper()
    return filters


def _try_object_id(value: str) -> ObjectId | None:
    try:
        return ObjectId(value)
    except Exception:
        return None


bearer_scheme = HTTPBearer()


def _get_current_staff(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Database = Depends(get_db),
) -> dict[str, Any]:
    payload = decode_access_token(credentials.credentials)
    if not payload or payload.get("role") != "staff":
        raise HTTPException(status_code=401, detail="Invalid staff token")
    staff_oid = _try_object_id(payload.get("sub", ""))
    if not staff_oid:
        raise HTTPException(status_code=401, detail="Invalid staff id")
    staff = db.staff_users.find_one({"_id": staff_oid})
    if not staff:
        raise HTTPException(status_code=401, detail="Staff user not found")
    return staff


router = APIRouter(prefix="/staff", tags=["staff"])


@router.get("/test-no-auth")
def test_endpoint() -> dict[str, str]:
    """Test endpoint to verify no auth is required."""
    return {"status": "success", "message": "No authentication required"}


def _read_table_file(file: UploadFile) -> pd.DataFrame:
    suffix = Path(file.filename).suffix.lower()
    file.file.seek(0)
    if suffix == ".csv":
        return pd.read_csv(file.file)
    return pd.read_excel(file.file)


def _clean_text(value: Any) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    if text.lower() == "nan":
        return ""
    return text


def _parse_float(value: Any) -> float:
    text = _clean_text(value)
    if not text:
        return 0.0
    try:
        return float(text)
    except ValueError:
        return 0.0


def _unique_videos(videos: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    unique: list[dict[str, Any]] = []
    for video in videos:
        url = video.get("url")
        if not url or url in seen:
            continue
        seen.add(url)
        unique.append(video)
    return unique


@router.get("/subjects")
def list_subjects(db: Database = Depends(get_db)) -> list[dict[str, Any]]:
    rows = db.subjects.find().sort("_id", -1)
    return [_serialize_subject(r) for r in rows]


@router.get("/students")
def list_students(db: Database = Depends(get_db)) -> list[dict[str, Any]]:
    rows = db.students.find().sort("_id", -1)
    return [_serialize_student(r) for r in rows]


@router.post("/subjects")
def create_subject(payload: SubjectCreate, db: Database = Depends(get_db)) -> dict[str, Any]:
    if db.subjects.find_one({"code": payload.code}):
        raise HTTPException(status_code=400, detail="Subject code already exists")
    doc = {
        "code": payload.code,
        "title": payload.title,
        "metadata_json": payload.metadata_json,
        "created_at": datetime.utcnow(),
    }
    result = db.subjects.insert_one(doc)
    return {"id": str(result.inserted_id)}


@router.post("/students")
def create_student(payload: StudentCreate, db: Database = Depends(get_db)) -> dict[str, Any]:
    if db.students.find_one({"roll_no": payload.roll_no}):
        raise HTTPException(status_code=400, detail="Roll number already exists")
    subject_id = None
    if payload.subject_code:
        subject = db.subjects.find_one({"code": payload.subject_code})
        if not subject:
            raise HTTPException(status_code=404, detail="Subject not found for student")
        subject_id = subject["_id"]
    doc = {
        "roll_no": payload.roll_no,
        "name": payload.name,
        "username": payload.username,
        "password_hash": get_password_hash(payload.password),
        "subject_id": subject_id,
        "created_at": datetime.utcnow(),
    }
    result = db.students.insert_one(doc)
    return {"id": str(result.inserted_id)}


@router.post("/students/bulk-upload")
def bulk_upload_students(
    file: UploadFile = File(...),
    subject_code: str | None = None,
    db: Database = Depends(get_db),
) -> dict[str, Any]:
    df = _read_table_file(file)
    created: list[str] = []
    failures: list[dict[str, Any]] = []
    subject_cache: dict[str, ObjectId] = {}
    for idx, row in df.iterrows():
        try:
            roll_no = _clean_text(row.get("roll_no") or row.get("rollnumber"))
            name = _clean_text(row.get("name") or row.get("student_name"))
            username = _clean_text(row.get("username") or row.get("user"))
            password = _clean_text(row.get("password") or row.get("pass") or "change-me")
            row_subject_code = _clean_text(row.get("subject_code"))
            if not roll_no or not name or not username:
                raise ValueError("Missing required column (roll_no/name/username)")
            if db.students.find_one({"roll_no": roll_no}):
                raise ValueError("Duplicate roll_no")
            target_subject = row_subject_code or subject_code
            subject_id = None
            if target_subject:
                if target_subject not in subject_cache:
                    subject_doc = db.subjects.find_one({"code": target_subject})
                    if not subject_doc:
                        raise ValueError("Subject code not found")
                    subject_cache[target_subject] = subject_doc["_id"]
                subject_id = subject_cache[target_subject]
            doc = {
                "roll_no": roll_no,
                "name": name,
                "username": username,
                "password_hash": get_password_hash(password),
                "subject_id": subject_id,
                "created_at": datetime.utcnow(),
            }
            result = db.students.insert_one(doc)
            created.append(str(result.inserted_id))
        except Exception as exc:
            failures.append(
                {"row": int(idx) + 1, "reason": str(exc)}
            )
    return {"created": created, "errors": failures}


@router.post("/precat/generate")
def generate_precat(payload: PreCatGenerateRequest, db: Database = Depends(get_db)) -> dict[str, Any]:
    subject = db.subjects.find_one({"_id": _to_object_id(payload.subject_id, "subject_id")})
    student = db.students.find_one({"_id": _to_object_id(payload.student_id, "student_id")})
    if not subject or not student:
        raise HTTPException(status_code=404, detail="Subject/Student not found")

    questions = generate_precat_mcqs(
        subject_code=subject["code"],
        subject_title=subject["title"],
        metadata_json=subject.get("metadata_json", {}),
        cycle=payload.cycle.upper(),
        question_count=payload.question_count,
        co_targets=payload.co_targets,
    )
    if not questions:
        raise HTTPException(status_code=500, detail="Failed to generate MCQs")

    session_doc = {
        "subject_id": subject["_id"],
        "student_id": student["_id"],
        "cycle": payload.cycle.upper(),
        "question_count": len(questions),
        "max_score": float(len(questions)),
        "total_score": 0.0,
        "weak_cos": [],
        "feedback_md": "",
        "created_at": datetime.utcnow(),
    }
    session_res = db.precat_sessions.insert_one(session_doc)
    session_id = session_res.inserted_id

    question_docs = []
    for idx, q in enumerate(questions, start=1):
        question_docs.append(
            {
                "session_id": session_id,
                "question_index": idx,
                "question_text": q["question_text"],
                "options": q["options"],
                "correct_option": q["correct_option"],
                "selected_option": None,
                "awarded_score": 0.0,
                "co": q["co"],
                "unit": q["unit"],
                "bloom_level": q["bloom_level"],
            }
        )
    db.precat_questions.insert_many(question_docs)
    return {"session_id": str(session_id), "question_count": len(questions)}


@router.get("/precat/{session_id}/diagnostic")
def get_precat_diagnostic(session_id: str, db: Database = Depends(get_db)) -> dict[str, Any]:
    session = db.precat_sessions.find_one({"_id": _to_object_id(session_id, "session_id")})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    recommendation_cursor = (
        db.recommendations
        .find({"pre_cat_session_id": session["_id"]})
        .sort("_id", -1)
        .limit(1)
    )
    recommendation = next(recommendation_cursor, None)
    return {
        "session_id": str(session["_id"]),
        "total_score": session.get("total_score", 0.0),
        "max_score": session.get("max_score", 0.0),
        "weak_cos": session.get("weak_cos", []),
        "feedback_md": session.get("feedback_md", ""),
        "recommendation_md": recommendation.get("recommendation_md", "") if recommendation else "",
        "videos": recommendation.get("videos_json", []) if recommendation else [],
    }


@router.get("/precat/sessions")
def list_precat_sessions(
    subject_id: str | None = None,
    student_id: str | None = None,
    cycle: str | None = None,
    db: Database = Depends(get_db),
) -> list[dict[str, Any]]:
    filters: dict[str, Any] = _resolve_filters(subject_id, cycle)
    if student_id:
        filters["student_id"] = _to_object_id(student_id, "student_id")
    rows = db.precat_sessions.find(filters).sort("_id", -1)
    return [
        {
            "session_id": str(r["_id"]),
            "subject_id": str(r["subject_id"]),
            "student_id": str(r["student_id"]),
            "cycle": r["cycle"],
            "question_count": r["question_count"],
            "score": r.get("total_score", 0.0),
            "max_score": r.get("max_score", 0.0),
            "created_at": r.get("created_at"),
        }
        for r in rows
    ]


@router.post("/cat-marks")
def create_cat_marks(payload: CatMarksCreate, db: Database = Depends(get_db)) -> dict[str, Any]:
    co_marks = {
        "CO1": payload.co1,
        "CO2": payload.co2,
        "CO3": payload.co3,
        "CO4": payload.co4,
        "CO5": payload.co5,
    }
    ok, msg = cat_cycle_split_ok(payload.cycle, co_marks)
    if not ok:
        raise HTTPException(status_code=400, detail=msg)

    doc = {
        "subject_id": _to_object_id(payload.subject_id, "subject_id"),
        "student_id": _to_object_id(payload.student_id, "student_id"),
        "cycle": payload.cycle.upper(),
        "co1": payload.co1,
        "co2": payload.co2,
        "co3": payload.co3,
        "co4": payload.co4,
        "co5": payload.co5,
        "total": sum(co_marks.values()),
        "created_at": datetime.utcnow(),
    }
    result = db.cat_marks.insert_one(doc)
    return {"id": str(result.inserted_id), "total": doc["total"]}


@router.post("/cat-marks/bulk-upload")
def bulk_cat_marks(
    cycle: str,
    subject_code: str,
    file: UploadFile = File(...),
    db: Database = Depends(get_db),
) -> dict[str, Any]:
    subject = db.subjects.find_one({"code": subject_code})
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")
    df = _read_table_file(file)
    created: list[str] = []
    failures: list[dict[str, Any]] = []
    for idx, row in df.iterrows():
        try:
            student_id_raw = _clean_text(row.get("student_id") or row.get("studentid"))
            roll_no = _clean_text(row.get("roll_no") or row.get("rollnumber"))
            username = _clean_text(row.get("username"))
            student = None
            if student_id_raw:
                candidate_oid = _try_object_id(student_id_raw)
                if candidate_oid:
                    student = db.students.find_one({"_id": candidate_oid})
            if not student and roll_no:
                student = db.students.find_one({"roll_no": roll_no})
            if not student and username:
                student = db.students.find_one({"username": username})
            if not student:
                raise ValueError("Student lookup failed")
            co_marks = {
                "CO1": _parse_float(row.get("co1") or row.get("clo1")),
                "CO2": _parse_float(row.get("co2") or row.get("clo2")),
                "CO3": _parse_float(row.get("co3") or row.get("clo3")),
                "CO4": _parse_float(row.get("co4") or row.get("clo4")),
                "CO5": _parse_float(row.get("co5") or row.get("clo5")),
            }
            ok, msg = cat_cycle_split_ok(cycle, co_marks)
            if not ok:
                raise ValueError(msg)
            doc = {
                "subject_id": subject["_id"],
                "student_id": student["_id"],
                "cycle": cycle.upper(),
                "co1": co_marks["CO1"],
                "co2": co_marks["CO2"],
                "co3": co_marks["CO3"],
                "co4": co_marks["CO4"],
                "co5": co_marks["CO5"],
                "total": sum(co_marks.values()),
                "created_at": datetime.utcnow(),
            }
            db.cat_marks.insert_one(doc)
            created.append(str(student["_id"]))
        except Exception as exc:
            failures.append({"row": int(idx) + 1, "reason": str(exc)})
    return {"created": created, "errors": failures}


@router.post("/risk/compute")
def compute_risk(payload: RiskComputeRequest, db: Database = Depends(get_db)) -> dict[str, Any]:
    filters = {
        "subject_id": _to_object_id(payload.subject_id, "subject_id"),
        "student_id": _to_object_id(payload.student_id, "student_id"),
        "cycle": payload.cycle.upper(),
    }
    latest_precat_cursor = db.precat_sessions.find(filters).sort("_id", -1).limit(1)
    session = next(latest_precat_cursor, None)
    latest_mark_cursor = db.cat_marks.find(filters).sort("_id", -1).limit(1)
    mark = next(latest_mark_cursor, None)
    if not session or not mark:
        raise HTTPException(status_code=404, detail="Pre-CAT or CAT marks missing")

    pre_pct = 100.0 * session.get("total_score", 0.0) / max(session.get("max_score", 1.0), 1.0)
    cat_pct = 100.0 * mark.get("total", 0.0) / 75.0
    status = compute_risk_status(pre_pct, cat_pct)
    details = build_risk_markdown(
        payload.cycle.upper(), pre_pct, cat_pct, status, session.get("weak_cos", [])
    )
    ra_doc = {
        "subject_id": filters["subject_id"],
        "student_id": filters["student_id"],
        "cycle": payload.cycle.upper(),
        "pre_cat_percent": pre_pct,
        "cat_percent": cat_pct,
        "status": status,
        "details_md": details,
        "factors_json": {
            "pre_cat_marks": pre_pct,
            "pre_cat_recommendation": session.get("feedback_md", ""),
            "cat_marks": cat_pct,
            "post_cat_risk_analysis": status,
            "weak_cos": session.get("weak_cos", []),
        },
        "created_at": datetime.utcnow(),
    }
    result = db.risk_analyses.insert_one(ra_doc)
    return {"risk_analysis_id": str(result.inserted_id), "status": status, "details_md": details}


@router.post("/roadmap/generate")
def generate_roadmap(payload: RoadmapRequest, db: Database = Depends(get_db)) -> dict[str, Any]:
    subject = db.subjects.find_one({"_id": _to_object_id(payload.subject_id, "subject_id")})
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    def latest_risk(cycle_value: str) -> dict[str, Any] | None:
        cursor = (
            db.risk_analyses
            .find({
                "subject_id": subject["_id"],
                "student_id": _to_object_id(payload.student_id, "student_id"),
                "cycle": cycle_value,
            })
            .sort("_id", -1)
            .limit(1)
        )
        return next(cursor, None)

    cat1 = latest_risk("CAT1")
    cat2 = latest_risk("CAT2")
    if not cat1 and not cat2:
        raise HTTPException(status_code=404, detail="No CAT risk data found")

    weakest: list[str] = []
    for risk_doc in (cat1, cat2):
        if risk_doc and risk_doc.get("status") in {"HIGH_RISK", "SLOW_PROGRESS"}:
            weakest.extend((risk_doc.get("factors_json", {}) or {}).get("weak_cos", []))
    weakest = list(dict.fromkeys(weakest))[:5]
    if not weakest:
        weakest = ["CO1", "CO2", "CO3"]

    factors = build_8_factor_payload(cat1.get("factors_json") if cat1 else None, cat2.get("factors_json") if cat2 else None)
    roadmap_md, videos = generate_semester_roadmap(subject["title"], weakest, factors)

    roadmap_doc = {
        "subject_id": subject["_id"],
        "student_id": _to_object_id(payload.student_id, "student_id"),
        "roadmap_md": roadmap_md,
        "weakest_cos": weakest,
        "factors_json": {"factors": factors, "videos": videos},
        "created_at": datetime.utcnow(),
    }
    result = db.semester_roadmaps.insert_one(roadmap_doc)
    return {"roadmap_id": str(result.inserted_id), "roadmap_md": roadmap_md, "videos": videos}


@router.get("/risk/summary")
def risk_summary(
    subject_id: str | None = None,
    cycle: str | None = None,
    db: Database = Depends(get_db),
) -> dict[str, Any]:
    from collections import Counter

    filters = _resolve_filters(subject_id, cycle)
    docs = list(db.risk_analyses.find(filters))
    if not docs:
        return {
            "subject_id": subject_id,
            "cycle": cycle.upper() if cycle else None,
            "total_reports": 0,
            "status_counts": {},
            "average_pre_cat_percent": 0.0,
            "average_cat_percent": 0.0,
            "weak_co_counts": {},
            "all_weak_counts": {},
        }

    status_counter: Counter[str] = Counter()
    weak_counter: Counter[str] = Counter()
    pre_sum = cat_sum = 0.0
    for doc in docs:
        status_counter[doc.get("status", "UNKNOWN")] += 1
        factors = doc.get("factors_json") or {}
        weak_cos = factors.get("weak_cos", [])
        weak_counter.update(weak_cos)
        pre_sum += float(factors.get("pre_cat_marks", doc.get("pre_cat_percent", 0.0)) or 0.0)
        cat_sum += float(factors.get("cat_marks", doc.get("cat_percent", 0.0)) or 0.0)

    total = len(docs)
    avg_pre = pre_sum / total if total else 0.0
    avg_cat = cat_sum / total if total else 0.0
    top_weak = weak_counter.most_common(5)

    return {
        "subject_id": subject_id,
        "cycle": cycle.upper() if cycle else None,
        "total_reports": total,
        "status_counts": dict(status_counter),
        "average_pre_cat_percent": round(avg_pre, 2),
        "average_cat_percent": round(avg_cat, 2),
        "weak_co_counts": {co: count for co, count in top_weak},
        "all_weak_counts": dict(weak_counter),
    }


@router.get("/analytics/class-risk")
def class_risk_analytics(
    subject_id: str | None = None,
    cycle: str | None = None,
    db: Database = Depends(get_db),
) -> dict[str, Any]:
    filters = _resolve_filters(subject_id, cycle)
    risk_docs = list(db.risk_analyses.find(filters))
    if not risk_docs:
        return {
            "subject_id": subject_id,
            "cycle": cycle.upper() if cycle else None,
            "student_count": 0,
            "status_counts": {},
            "avg_pre_cat_percent": 0.0,
            "avg_cat_percent": 0.0,
            "weak_co_rank": {},
            "popular_recommendations": [],
            "recommended_videos": [],
        }

    status_counter: Counter[str] = Counter()
    weak_counter: Counter[str] = Counter()
    total_pre = total_cat = 0.0
    student_ids: set[str] = set()
    for doc in risk_docs:
        status_counter[doc.get("status", "UNKNOWN")] += 1
        student_ids.add(str(doc.get("student_id")))
        factors = doc.get("factors_json", {}) or {}
        total_pre += float(factors.get("pre_cat_marks") or doc.get("pre_cat_percent", 0.0))
        total_cat += float(factors.get("cat_marks") or doc.get("cat_percent", 0.0))
        weak_counter.update(factors.get("weak_cos", []))

    rec_cursor = db.recommendations.find(filters).sort("_id", -1).limit(20)
    all_videos: list[dict[str, Any]] = []
    recommendation_topics: Counter[str] = Counter()
    for rec in rec_cursor:
        all_videos.extend(rec.get("videos_json", []) or [])
        for co in rec.get("recommendation_md", "").splitlines():
            if co.startswith("- "):
                recommendation_topics.update([co[2:].strip()])

    unique_videos = _unique_videos(all_videos)
    avg_pre = total_pre / len(risk_docs)
    avg_cat = total_cat / len(risk_docs)
    topic_rank = [topic for topic, _ in recommendation_topics.most_common(6)]

    return {
        "subject_id": subject_id,
        "cycle": cycle.upper() if cycle else None,
        "student_count": len(student_ids),
        "status_counts": dict(status_counter),
        "avg_pre_cat_percent": round(avg_pre, 2),
        "avg_cat_percent": round(avg_cat, 2),
        "weak_co_rank": {co: count for co, count in weak_counter.most_common(5)},
        "popular_recommendations": topic_rank,
        "recommended_videos": unique_videos,
    }


@router.get("/analytics/students-table")
def students_performance_table(
    subject_id: str | None = None,
    cycle: str = "CAT1",
    db: Database = Depends(get_db),
) -> dict[str, Any]:
    cycle_val = cycle.upper()
    students_filter: dict[str, Any] = {}
    subject_oid: ObjectId | None = None
    if subject_id:
        subject_oid = _to_object_id(subject_id, "subject_id")
        students_filter["subject_id"] = subject_oid

    students = list(db.students.find(students_filter).sort("roll_no", 1))
    rows: list[dict[str, Any]] = []
    for student in students:
        mark_filter = {"student_id": student["_id"], "cycle": cycle_val}
        if subject_oid:
            mark_filter["subject_id"] = subject_oid
        mark = db.cat_marks.find_one(mark_filter, sort=[("_id", -1)])
        risk_filter = {"student_id": student["_id"], "cycle": cycle_val}
        if subject_oid:
            risk_filter["subject_id"] = subject_oid
        risk = db.risk_analyses.find_one(risk_filter, sort=[("_id", -1)])

        rows.append(
            {
                "student_id": str(student["_id"]),
                "roll_no": student.get("roll_no"),
                "name": student.get("name"),
                "username": student.get("username"),
                "co1": float(mark.get("co1", 0.0)) if mark else 0.0,
                "co2": float(mark.get("co2", 0.0)) if mark else 0.0,
                "co3": float(mark.get("co3", 0.0)) if mark else 0.0,
                "co4": float(mark.get("co4", 0.0)) if mark else 0.0,
                "co5": float(mark.get("co5", 0.0)) if mark else 0.0,
                "total": float(mark.get("total", 0.0)) if mark else 0.0,
                "risk_status": risk.get("status", "N/A") if risk else "N/A",
            }
        )

    return {
        "subject_id": subject_id,
        "cycle": cycle_val,
        "total_students": len(rows),
        "rows": rows,
    }
