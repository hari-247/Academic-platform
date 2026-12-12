from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class SubjectCreate(BaseModel):
    code: str
    title: str
    metadata_json: dict[str, Any] = Field(default_factory=dict)


class StudentCreate(BaseModel):
    roll_no: str
    name: str
    username: str
    password: str
    subject_code: str | None = None


class PreCatGenerateRequest(BaseModel):
    subject_id: str
    student_id: str
    cycle: str  # CAT1 or CAT2
    question_count: int = 25
    co_targets: list[str] = Field(default_factory=list)


class MCQQuestion(BaseModel):
    question_text: str
    options: list[str]
    correct_option: int
    co: str
    unit: str
    bloom_level: str


class PreCatSubmitRequest(BaseModel):
    answers: dict[str, int]  # question_id -> selected option index


class CatMarksCreate(BaseModel):
    subject_id: str
    student_id: str
    cycle: str
    co1: float = 0
    co2: float = 0
    co3: float = 0
    co4: float = 0
    co5: float = 0


class RiskComputeRequest(BaseModel):
    subject_id: str
    student_id: str
    cycle: str


class RoadmapRequest(BaseModel):
    subject_id: str
    student_id: str


class RecommendationFromFeedbackRequest(BaseModel):
    subject_id: str
    cycle: str = "CAT1"
    feedback: str = ""
    weak_cos: list[str] = Field(default_factory=list)


class AuthLoginRequest(BaseModel):
    username: str
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str
    role: str
    user_id: str


class StaffRegistrationRequest(BaseModel):
    username: str
    password: str
    name: str
    subjects: list[str] = Field(default_factory=list)
    master_key: str
