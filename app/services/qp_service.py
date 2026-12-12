from __future__ import annotations

import json
import re
from typing import Any

from .llm_service import build_ollama_agent


def _extract_json_array(raw: str) -> list[dict[str, Any]]:
    match = re.search(r"\[[\s\S]*\]", raw or "")
    if not match:
        return []
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return []
    return data if isinstance(data, list) else []


def _clean_questions(questions: list[dict[str, Any]], question_count: int) -> list[dict[str, Any]]:
    """Clean and validate question format."""
    clean: list[dict[str, Any]] = []
    for q in questions[:question_count]:
        opts = q.get("options", [])
        if not isinstance(opts, list) or len(opts) != 4:
            continue
        try:
            correct = int(q.get("correct_option", 0))
        except Exception:
            correct = 0
        clean.append(
            {
                "question_text": str(q.get("question_text", "")).strip(),
                "options": [str(x) for x in opts],
                "correct_option": max(0, min(3, correct)),
                "co": str(q.get("co", "CO1")).strip(),
                "unit": str(q.get("unit", "")).strip(),
                "bloom_level": str(q.get("bloom_level", "Understand")).strip(),
            }
        )
    return clean


def generate_precat_mcqs(
    subject_code: str,
    subject_title: str,
    metadata_json: dict[str, Any],
    cycle: str,
    question_count: int,
    co_targets: list[str],
) -> list[dict[str, Any]]:
    """
    Generate Pre-CAT MCQ questions using the Blooms Assessment Agent.
    
    Integration with Blooms Agent:
    - Calls the Blooms agent for AI-powered question generation
    - Input: subject metadata, CO targets, Bloom levels, question count
    - Output: List of MCQ questions with proper difficulty distribution
    - Fallback: Returns LLM-generated or mock questions if agent fails
    """
    unit_portions = metadata_json.get("units", [])
    co_map = metadata_json.get("co_map", {})

    # Try Blooms agent first
    try:
        from .blooms_agent_service import generate_questions_via_blooms_agent
        
        questions = generate_questions_via_blooms_agent(
            subject_code=subject_code,
            subject_title=subject_title,
            metadata_json=metadata_json,
            cycle=cycle,
            question_count=question_count,
            co_targets=co_targets,
        )
        
        if questions:
            print(f"Successfully generated {len(questions)} questions via Blooms agent")
            # Clean and validate the questions
            clean = _clean_questions(questions, question_count)
            if clean:
                return clean
    except Exception as e:
        print(f"Blooms agent failed: {e}. Falling back to LLM generation.")
    
    # Fallback to LLM generation
    try:
        agent = build_ollama_agent(
            "You are an MCQ paper setter. "
            "Return ONLY JSON array. "
            "Each object must have: question_text, options(4 strings), correct_option(0-3), co, unit, bloom_level."
        )

        prompt = (
            f"Generate {question_count} MCQs for {subject_code} - {subject_title}.\n"
            f"Cycle: {cycle}\n"
            f"Target COs: {co_targets}\n"
            f"Course outcomes: {json.dumps(co_map)}\n"
            f"Unit portions: {json.dumps(unit_portions)}\n"
            "Rules: balanced Bloom levels, no duplicate questions, unambiguous options."
        )
        response = agent(prompt)
        raw = str(response.content) if hasattr(response, "content") else str(response)
        questions = _extract_json_array(raw)
    except Exception as e:
        # Final fallback to mock questions
        print(f"LLM generation failed: {e}. Using fallback mock questions.")
        questions = _generate_fallback_questions(subject_code, question_count, co_targets)

    return _clean_questions(questions, question_count)


def _generate_fallback_questions(
    subject_code: str,
    question_count: int,
    co_targets: list[str],
) -> list[dict[str, Any]]:
    """
    Generate fallback mock questions when Blooms agent is unavailable.
    """
    fallback_questions = []
    cos = co_targets if co_targets else ["CO1", "CO2", "CO3"]
    bloom_levels = ["Remember", "Understand", "Apply", "Analyze"]
    
    for i in range(question_count):
        co = cos[i % len(cos)]
        bloom = bloom_levels[i % len(bloom_levels)]
        fallback_questions.append({
            "question_text": f"Sample question {i+1} for {subject_code} - {co}",
            "options": [
                f"Option A for question {i+1}",
                f"Option B for question {i+1}",
                f"Option C for question {i+1}",
                f"Option D for question {i+1}",
            ],
            "correct_option": i % 4,
            "co": co,
            "unit": f"UNIT {(i % 5) + 1}",
            "bloom_level": bloom,
        })
    
    return fallback_questions
