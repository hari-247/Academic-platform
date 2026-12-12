from __future__ import annotations

import json
import os
import re
from collections import defaultdict
from dataclasses import dataclass
from typing import Any

import yaml
from strands import Agent
from strands.models.ollama import OllamaModel


BLOOMS_ORDER = ["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"]


@dataclass
class AssessmentResult:
    overall_ratio: float
    unit_scores: dict[str, float]
    portion_scores: dict[str, float]
    bloom_scores: dict[str, float]
    co_scores: dict[str, float]
    weak_areas: list[dict[str, Any]]
    feedback: str


def load_course_config(path: str) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _build_model() -> OllamaModel:
    # Match previously used local model defaults.
    ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    ollama_model = os.getenv("OLLAMA_MODEL_ID", "llama3.2:3b")
    return OllamaModel(host=ollama_host, model_id=ollama_model)


def _extract_json_array(raw_text: str) -> list[dict[str, Any]]:
    if not raw_text:
        return []
    match = re.search(r"\[[\s\S]*\]", raw_text)
    if not match:
        return []
    try:
        parsed = json.loads(match.group(0))
    except json.JSONDecodeError:
        return []
    return parsed if isinstance(parsed, list) else []


def _extract_json_object(raw_text: str) -> dict[str, Any]:
    if not raw_text:
        return {}
    match = re.search(r"\{[\s\S]*\}", raw_text)
    if not match:
        return {}
    try:
        parsed = json.loads(match.group(0))
    except json.JSONDecodeError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _normalize_bloom(level: str) -> str:
    level = (level or "").strip().title()
    if level in BLOOMS_ORDER:
        return level
    return "Understand"


def _fallback_questions(
    units: list[dict[str, Any]],
    qpu: dict[str, int],
    score_per_question: int,
) -> list[dict[str, Any]]:
    questions: list[dict[str, Any]] = []
    q_id = 1
    for unit in units:
        unit_id = unit["id"]
        title = unit["title"]
        portions = unit.get("portions", [])
        cos = unit.get("mapped_cos", [])
        blooms = unit.get("bloom_levels", ["Remember", "Understand", "Apply"])
        target = qpu.get(unit_id, 0)
        for i in range(target):
            portion = portions[i % len(portions)] if portions else title
            co = cos[i % len(cos)] if cos else "CO?"
            bloom = blooms[i % len(blooms)]
            questions.append(
                {
                    "id": f"Q{q_id}",
                    "unit_id": unit_id,
                    "unit_title": title,
                    "portion": portion,
                    "co": co,
                    "bloom_level": _normalize_bloom(bloom),
                    "question": f"({bloom}) Solve a short problem on '{portion}' and explain each step.",
                    "max_score": score_per_question,
                }
            )
            q_id += 1
    return questions


def _validate_and_fill_questions(
    generated: list[dict[str, Any]],
    units: list[dict[str, Any]],
    qpu: dict[str, int],
    score_per_question: int,
) -> list[dict[str, Any]]:
    by_unit: dict[str, list[dict[str, Any]]] = defaultdict(list)
    unit_map = {u["id"]: u for u in units}

    for row in generated:
        unit_id = str(row.get("unit_id", "")).strip()
        if unit_id not in unit_map:
            continue
        question = str(row.get("question", "")).strip()
        if not question:
            continue
        clean = {
            "unit_id": unit_id,
            "unit_title": unit_map[unit_id]["title"],
            "portion": str(row.get("portion", "")).strip() or unit_map[unit_id]["title"],
            "co": str(row.get("co", "")).strip() or (unit_map[unit_id].get("mapped_cos", ["CO?"])[0]),
            "bloom_level": _normalize_bloom(str(row.get("bloom_level", ""))),
            "question": question,
            "max_score": score_per_question,
        }
        by_unit[unit_id].append(clean)

    final_questions: list[dict[str, Any]] = []
    q_id = 1
    fallback_pool = _fallback_questions(units, qpu, score_per_question)
    fallback_by_unit: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in fallback_pool:
        fallback_by_unit[f["unit_id"]].append(f)

    for unit in units:
        unit_id = unit["id"]
        need = qpu.get(unit_id, 0)
        have = by_unit.get(unit_id, [])[:need]
        while len(have) < need and fallback_by_unit[unit_id]:
            have.append(fallback_by_unit[unit_id].pop(0))
        for row in have:
            row["id"] = f"Q{q_id}"
            final_questions.append(row)
            q_id += 1
    return final_questions


def generate_questions(
    config: dict[str, Any],
    questions_per_unit: dict[str, int],
) -> list[dict[str, Any]]:
    units = config.get("units", [])
    score_per_question = int(config.get("assessment", {}).get("score_per_question", 5))

    generation_contract = []
    for u in units:
        generation_contract.append(
            {
                "unit_id": u["id"],
                "unit_title": u["title"],
                "mapped_cos": u.get("mapped_cos", []),
                "bloom_levels": u.get("bloom_levels", []),
                "portions": u.get("portions", []),
                "question_count": int(questions_per_unit.get(u["id"], 0)),
            }
        )

    model = _build_model()
    agent_kwargs: dict[str, Any] = {
        "model": model,
        "system_prompt": (
            "You are an assessment generator for engineering courses.\n"
            "Generate clear, exam-style questions using Bloom's taxonomy.\n"
            "Return only JSON array with objects containing keys: "
            "unit_id, portion, co, bloom_level, question.\n"
            "Respect exact question_count per unit.\n"
            "Distribute questions across listed bloom_levels and portions in each unit.\n"
            "No markdown, no explanation, no extra keys."
        )
    }
    agent = Agent(**agent_kwargs)

    prompt = (
        "Generate assessment questions from this unit contract:\n"
        f"{json.dumps(generation_contract, ensure_ascii=True, indent=2)}\n\n"
        "Rules:\n"
        "- Each question must map to one listed portion and one mapped CO.\n"
        "- Use varied cognitive levels from bloom_levels.\n"
        "- Keep each question concise and testable.\n"
        "- Return only JSON array."
    )

    response = agent(prompt)
    if hasattr(response, "content"):
        raw_text = str(response.content)
    else:
        raw_text = str(response)
    parsed = _extract_json_array(raw_text)
    return _validate_and_fill_questions(parsed, units, questions_per_unit, score_per_question)


def grade_candidate_answers(
    questions: list[dict[str, Any]],
    candidate_answers: dict[str, str],
) -> tuple[dict[str, int], dict[str, str]]:
    """Grade candidate text answers using the same Ollama model."""
    model = _build_model()
    scorer = Agent(
        model=model,
        system_prompt=(
            "You are a strict but fair evaluator for engineering math answers.\n"
            "Given one question and one candidate answer, assign a score from 0 to max_score.\n"
            "Scoring criteria: correctness, completeness, reasoning clarity, formula usage where needed.\n"
            "Return ONLY JSON object with keys: score, rationale.\n"
            "rationale must be one concise sentence."
        ),
    )

    scores: dict[str, int] = {}
    rationales: dict[str, str] = {}

    for q in questions:
        qid = q["id"]
        max_score = int(q.get("max_score", 5))
        answer = str(candidate_answers.get(qid, "")).strip()
        if not answer:
            scores[qid] = 0
            rationales[qid] = "No answer submitted."
            continue

        prompt = (
            "Evaluate this response.\n"
            f"Question: {q['question']}\n"
            f"Bloom level: {q['bloom_level']}\n"
            f"Topic/portion: {q['portion']}\n"
            f"Max score: {max_score}\n"
            f"Candidate answer: {answer}\n\n"
            "Return only JSON."
        )

        response = scorer(prompt)
        raw = str(response.content) if hasattr(response, "content") else str(response)
        parsed = _extract_json_object(raw)

        score = parsed.get("score", 0)
        rationale = str(parsed.get("rationale", "")).strip()
        try:
            score_int = int(score)
        except (ValueError, TypeError):
            score_int = 0
        scores[qid] = max(0, min(max_score, score_int))
        rationales[qid] = rationale or "Scored using rubric on correctness and explanation quality."

    return scores, rationales


def analyze_attempt(
    config: dict[str, Any],
    questions: list[dict[str, Any]],
    scored_answers: dict[str, int],
) -> AssessmentResult:
    threshold = float(config.get("assessment", {}).get("weakness_threshold_ratio", 0.6))
    total_scored = 0.0
    total_possible = 0.0

    unit_bucket: dict[str, list[float]] = defaultdict(list)
    portion_bucket: dict[str, list[float]] = defaultdict(list)
    bloom_bucket: dict[str, list[float]] = defaultdict(list)
    co_bucket: dict[str, list[float]] = defaultdict(list)

    for q in questions:
        qid = q["id"]
        max_score = int(q.get("max_score", 5))
        score = int(scored_answers.get(qid, 0))
        ratio = 0.0 if max_score <= 0 else max(0.0, min(1.0, score / max_score))

        total_scored += score
        total_possible += max_score
        unit_bucket[q["unit_id"]].append(ratio)
        portion_bucket[f"{q['unit_id']} | {q['portion']}"].append(ratio)
        bloom_bucket[q["bloom_level"]].append(ratio)
        co_bucket[q["co"]].append(ratio)

    def avg_map(bucket: dict[str, list[float]]) -> dict[str, float]:
        return {k: (sum(v) / len(v) if v else 0.0) for k, v in bucket.items()}

    unit_scores = avg_map(unit_bucket)
    portion_scores = avg_map(portion_bucket)
    bloom_scores = avg_map(bloom_bucket)
    co_scores = avg_map(co_bucket)

    weak_areas: list[dict[str, Any]] = []
    for k, v in sorted(portion_scores.items(), key=lambda x: x[1]):
        if v < threshold:
            weak_areas.append({"type": "Portion", "name": k, "score_ratio": v})
    for k, v in sorted(bloom_scores.items(), key=lambda x: x[1]):
        if v < threshold:
            weak_areas.append({"type": "Bloom", "name": k, "score_ratio": v})
    for k, v in sorted(co_scores.items(), key=lambda x: x[1]):
        if v < threshold:
            weak_areas.append({"type": "CO", "name": k, "score_ratio": v})

    overall = 0.0 if total_possible == 0 else total_scored / total_possible
    top_weak = weak_areas[:6]
    if not top_weak:
        feedback = "Performance is consistent across units and Bloom levels. Continue mixed-practice revision."
    else:
        bullet_text = "\n".join(
            [f"- {w['type']}: {w['name']} ({w['score_ratio'] * 100:.1f}%)" for w in top_weak]
        )
        feedback = (
            f"Overall score: {overall * 100:.1f}%.\n"
            "Primary weak areas detected:\n"
            f"{bullet_text}\n"
            "Recommendation: prioritize low-scoring portions first, then practice Apply/Analyze level problems."
        )

    return AssessmentResult(
        overall_ratio=overall,
        unit_scores=unit_scores,
        portion_scores=portion_scores,
        bloom_scores=bloom_scores,
        co_scores=co_scores,
        weak_areas=weak_areas,
        feedback=feedback,
    )
