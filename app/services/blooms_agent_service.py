"""
Service to integrate with the Blooms Assessment Agent for question generation.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

# Add blooms agent to path
blooms_path = Path(__file__).parent.parent.parent / "blooms_assessment_agent"
if str(blooms_path) not in sys.path:
    sys.path.insert(0, str(blooms_path))


def generate_questions_via_blooms_agent(
    subject_code: str,
    subject_title: str,
    metadata_json: dict[str, Any],
    cycle: str,
    question_count: int,
    co_targets: list[str],
) -> list[dict[str, Any]]:
    """
    Generate questions using the Blooms Assessment Agent.
    
    Args:
        subject_code: Subject code (e.g., MA3151)
        subject_title: Subject title
        metadata_json: Subject metadata with units, COs, etc.
        cycle: CAT1 or CAT2
        question_count: Total number of questions to generate
        co_targets: List of target COs
    
    Returns:
        List of question dictionaries with MCQ format
    """
    try:
        from question_agent import generate_questions, load_course_config
        
        # Build a temporary config matching the blooms agent format
        config = _build_blooms_config(
            subject_code, subject_title, metadata_json, co_targets
        )
        
        # Calculate questions per unit
        units = config.get("units", [])
        if not units:
            return []
        
        questions_per_unit = {}
        base_count = question_count // len(units)
        remainder = question_count % len(units)
        
        for i, unit in enumerate(units):
            unit_id = unit["id"]
            questions_per_unit[unit_id] = base_count + (1 if i < remainder else 0)
        
        # Generate questions using blooms agent
        blooms_questions = generate_questions(config, questions_per_unit)
        
        # Convert to MCQ format expected by the backend
        mcq_questions = _convert_to_mcq_format(blooms_questions)
        
        return mcq_questions
        
    except Exception as e:
        print(f"Blooms agent generation failed: {e}")
        return []


def _build_blooms_config(
    subject_code: str,
    subject_title: str,
    metadata_json: dict[str, Any],
    co_targets: list[str],
) -> dict[str, Any]:
    """Build a config dict matching the blooms agent YAML format."""
    
    co_map = metadata_json.get("co_map", {})
    units_data = metadata_json.get("units", [])
    
    # Build units in blooms format
    blooms_units = []
    for unit_data in units_data:
        unit_id = unit_data.get("id", "UNIT1")
        unit_title = unit_data.get("title", "")
        portions = unit_data.get("portions", [unit_title])
        
        # Map COs to this unit (use co_targets if provided, else all COs)
        mapped_cos = co_targets if co_targets else list(co_map.keys())
        
        # Default bloom levels
        bloom_levels = ["Remember", "Understand", "Apply", "Analyze"]
        
        blooms_units.append({
            "id": unit_id,
            "title": unit_title,
            "portions": portions,
            "mapped_cos": mapped_cos,
            "bloom_levels": bloom_levels,
        })
    
    return {
        "course": {
            "code": subject_code,
            "title": subject_title,
            "co_map": co_map,
        },
        "units": blooms_units,
        "assessment": {
            "score_per_question": 1,
            "weakness_threshold_ratio": 0.6,
        },
    }


def _convert_to_mcq_format(blooms_questions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Convert blooms agent questions (descriptive) to MCQ format.
    
    Note: The blooms agent generates descriptive questions, so we need to
    either convert them to MCQs or use them as-is. For now, we'll generate
    simple MCQs based on the question text.
    """
    mcq_questions = []
    
    for q in blooms_questions:
        # Extract question details
        question_text = q.get("question", "")
        unit_id = q.get("unit_id", "UNIT1")
        co = q.get("co", "CO1")
        bloom_level = q.get("bloom_level", "Understand")
        portion = q.get("portion", "")
        
        # For now, create a simple MCQ wrapper
        # In production, you'd want to use an LLM to convert descriptive to MCQ
        mcq_questions.append({
            "question_text": question_text,
            "options": [
                "Option A (placeholder)",
                "Option B (placeholder)",
                "Option C (placeholder)",
                "Option D (placeholder)",
            ],
            "correct_option": 0,  # Default to first option
            "co": co,
            "unit": unit_id,
            "bloom_level": bloom_level,
        })
    
    return mcq_questions
