from __future__ import annotations

from datetime import datetime
import os
from typing import Any

from pymongo.database import Database

from .auth_service import get_password_hash


DEMO_STAFF = {
    "username": "staff_demo",
    "name": "Dr. Priya Raman",
}



def _subject_metadata(code: str) -> dict[str, Any]:
    if code == "MA3151":
        return {
            "units": [
                {"name": "UNIT 1", "title": "Matrices", "portions": ["Eigenvalues", "Eigenvectors", "Diagonalization"], "co": ["CO1"]},
                {"name": "UNIT 2", "title": "Differential Calculus", "portions": ["Limits", "Continuity", "Derivatives"], "co": ["CO2"]},
                {"name": "UNIT 3", "title": "Multivariable Calculus", "portions": ["Partial derivatives", "Jacobians", "Taylor series"], "co": ["CO3"]},
                {"name": "UNIT 4", "title": "Integral Calculus", "portions": ["Definite integrals", "Partial fractions", "Applications"], "co": ["CO4"]},
                {"name": "UNIT 5", "title": "Multiple Integrals", "portions": ["Double integrals", "Triple integrals", "Moments"], "co": ["CO5"]},
            ],
            "co_map": {
                "CO1": "Apply matrix algebra to solve practical problems.",
                "CO2": "Use differential calculus in engineering applications.",
                "CO3": "Apply multivariable calculus concepts.",
                "CO4": "Solve problems using integration methods.",
                "CO5": "Use multiple integrals for area and volume problems.",
            },
        }
    return {
        "units": [
            {"name": "UNIT 1", "title": "Computer Organization Basics", "portions": ["Binary arithmetic", "Instruction formats"], "co": ["CO1"]},
            {"name": "UNIT 2", "title": "Instruction Set Architecture", "portions": ["Addressing modes", "RISC vs CISC"], "co": ["CO2"]},
            {"name": "UNIT 3", "title": "Pipelining", "portions": ["Hazards", "Forwarding", "Branch prediction"], "co": ["CO3"]},
            {"name": "UNIT 4", "title": "Memory Hierarchy", "portions": ["Cache mapping", "Virtual memory"], "co": ["CO4"]},
            {"name": "UNIT 5", "title": "Parallel Processing", "portions": ["SIMD", "GPU basics", "Multicore"], "co": ["CO5"]},
        ],
        "co_map": {
            "CO1": "Understand binary and machine-level computation.",
            "CO2": "Analyze ISA features and instruction behavior.",
            "CO3": "Evaluate pipelined processor performance.",
            "CO4": "Apply cache and memory hierarchy concepts.",
            "CO5": "Reason about parallel processing models.",
        },
    }


def seed_demo_data(db: Database) -> None:
    demo_staff_password = os.getenv("ACADEMIC_DEMO_STAFF_PASSWORD", "")
    demo_student_password = os.getenv("ACADEMIC_DEMO_STUDENT_PASSWORD", "")
    if min(len(demo_staff_password), len(demo_student_password)) < 16:
        raise RuntimeError("Set separate demo staff and student passwords of at least 16 characters.")
    staff_subject_codes = ["MA3151", "CS3301"]
    subjects = [
        {"code": "MA3151", "title": "Matrices and Calculus"},
        {"code": "CS3301", "title": "Computer Architecture"},
    ]

    for subject in subjects:
        db.subjects.update_one(
            {"code": subject["code"]},
            {"$set": {
                "title": subject["title"],
                "metadata_json": _subject_metadata(subject["code"]),
                "created_at": datetime.utcnow(),
            }},
            upsert=True,
        )

    db.staff_users.update_one(
        {"username": DEMO_STAFF["username"]},
        {"$set": {
            "name": DEMO_STAFF["name"],
            "password_hash": get_password_hash(demo_staff_password),
            "subjects": staff_subject_codes,
            "created_at": datetime.utcnow(),
        }},
        upsert=True,
    )

    subject_map = {s["code"]: s["_id"] for s in db.subjects.find({"code": {"$in": staff_subject_codes}})}
    students = [
        ("DEMO001", "Demo Student 1", "demo-student-1", "MA3151"),
        ("DEMO002", "Demo Student 2", "demo-student-2", "MA3151"),
        ("DEMO003", "Demo Student 3", "demo-student-3", "MA3151"),
        ("DEMO004", "Demo Student 4", "demo-student-4", "MA3151"),
        ("DEMO005", "Demo Student 5", "demo-student-5", "MA3151"),
        ("DEMO006", "Demo Student 6", "demo-student-6", "CS3301"),
        ("DEMO007", "Demo Student 7", "demo-student-7", "CS3301"),
        ("DEMO008", "Demo Student 8", "demo-student-8", "CS3301"),
        ("DEMO009", "Demo Student 9", "demo-student-9", "CS3301"),
        ("DEMO010", "Demo Student 10", "demo-student-10", "CS3301"),
    ]

    for roll_no, name, username, sub_code in students:
        db.students.update_one(
            {"roll_no": roll_no},
            {"$set": {
                "name": name,
                "username": username,
                "password_hash": get_password_hash(demo_student_password),
                "subject_id": subject_map.get(sub_code),
                "created_at": datetime.utcnow(),
            }},
            upsert=True,
        )

    # Seed sample CAT marks + risk records for walkthrough analytics.
    for idx, student in enumerate(db.students.find().sort("roll_no", 1)):
        subject_id = student.get("subject_id")
        if not subject_id:
            continue
        cycle = "CAT1"
        cat_total = 38 + (idx % 5) * 7
        pre_pct = 45 + (idx % 4) * 8
        cat_pct = min(100, cat_total / 75 * 100)
        status = "ON_TRACK" if cat_pct >= 60 else ("SLOW_PROGRESS" if cat_pct > pre_pct else "HIGH_RISK")
        weak_cos = ["CO2", "CO3"] if status != "ON_TRACK" else ["CO4"]

        db.cat_marks.update_one(
            {"student_id": student["_id"], "subject_id": subject_id, "cycle": cycle},
            {"$set": {
                "co1": round(min(30, cat_total * 0.35), 2),
                "co2": round(min(30, cat_total * 0.4), 2),
                "co3": round(min(15, cat_total * 0.25), 2),
                "co4": 0.0,
                "co5": 0.0,
                "total": round(cat_total, 2),
                "created_at": datetime.utcnow(),
            }},
            upsert=True,
        )

        db.risk_analyses.update_one(
            {"student_id": student["_id"], "subject_id": subject_id, "cycle": cycle},
            {"$set": {
                "pre_cat_percent": round(pre_pct, 2),
                "cat_percent": round(cat_pct, 2),
                "status": status,
                "details_md": f"## {cycle} Risk Analysis\n- Pre-CAT: {pre_pct:.1f}%\n- CAT: {cat_pct:.1f}%\n- Status: **{status}**",
                "factors_json": {
                    "pre_cat_marks": round(pre_pct, 2),
                    "pre_cat_recommendation": "Focus on weak outcomes and targeted practice.",
                    "cat_marks": round(cat_pct, 2),
                    "post_cat_risk_analysis": status,
                    "weak_cos": weak_cos,
                },
                "created_at": datetime.utcnow(),
            }},
            upsert=True,
        )
