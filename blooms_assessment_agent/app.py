from __future__ import annotations

import os
from typing import Any

import streamlit as st

from question_agent import (
    analyze_attempt,
    generate_questions,
    grade_candidate_answers,
    load_course_config,
)


st.set_page_config(page_title="Bloom Assessment Agent", page_icon="🧠", layout="wide")


def _init_state() -> None:
    if "questions" not in st.session_state:
        st.session_state.questions = []
    if "answers" not in st.session_state:
        st.session_state.answers = {}
    if "scores" not in st.session_state:
        st.session_state.scores = {}
    if "rationales" not in st.session_state:
        st.session_state.rationales = {}
    if "config_path" not in st.session_state:
        st.session_state.config_path = "course_config.yaml"


def _resolve_config(path: str) -> str:
    if os.path.isabs(path):
        return path
    return os.path.join(os.path.dirname(__file__), path)


def _question_counts(config: dict[str, Any]) -> dict[str, int]:
    defaults = config.get("assessment", {}).get("default_questions_per_unit", {})
    counts: dict[str, int] = {}
    for unit in config.get("units", []):
        counts[unit["id"]] = int(defaults.get(unit["id"], 5))
    return counts


def _render_generation_panel(config: dict[str, Any]) -> dict[str, int]:
    st.subheader("Question Settings")
    st.caption("Set question count per unit. This is fully configurable.")
    current = _question_counts(config)
    cols = st.columns(3)
    i = 0
    edited: dict[str, int] = {}
    for unit in config.get("units", []):
        with cols[i % 3]:
            edited[unit["id"]] = st.number_input(
                f"{unit['id']} ({unit['title']})",
                min_value=1,
                max_value=25,
                value=current[unit["id"]],
                step=1,
            )
        i += 1
    st.info(f"Total questions configured: {sum(edited.values())}")
    return edited


def _render_question_sheet(questions: list[dict[str, Any]], default_max: int) -> None:
    st.subheader("Candidate Answer Sheet")
    st.caption("Enter candidate answers. Marks are assigned automatically by the agent.")
    grouped: dict[str, list[dict[str, Any]]] = {}
    for q in questions:
        grouped.setdefault(q["unit_id"], []).append(q)

    for unit_id, q_list in grouped.items():
        st.markdown(f"### {unit_id} - {q_list[0]['unit_title']}")
        for q in q_list:
            qid = q["id"]
            st.markdown(
                f"**{qid}. [{q['bloom_level']}] {q['question']}**\n\n"
                f"`Portion:` {q['portion']}  |  `CO:` {q['co']}"
            )
            key = f"ans_{qid}"
            st.session_state.answers[qid] = st.text_area(
                f"Answer for {qid}",
                value=str(st.session_state.answers.get(qid, "")),
                height=110,
                key=key,
            )
            if qid in st.session_state.scores:
                st.caption(
                    f"Awarded: {st.session_state.scores[qid]}/{int(q.get('max_score', default_max))} | "
                    f"{st.session_state.rationales.get(qid, '')}"
                )


def _render_analysis(config: dict[str, Any], questions: list[dict[str, Any]]) -> None:
    if st.button("Auto Grade Answers", type="primary"):
        with st.spinner("Evaluating answers with Ollama..."):
            scores, rationales = grade_candidate_answers(questions, st.session_state.answers)
            st.session_state.scores = scores
            st.session_state.rationales = rationales
        st.success("Auto-grading complete. You can now analyze weak areas.")

    if st.button("Analyze Weak Areas"):
        if not st.session_state.scores:
            st.warning("Please click 'Auto Grade Answers' first.")
            return
        result = analyze_attempt(config, questions, st.session_state.scores)
        st.success(f"Overall Score: {result.overall_ratio * 100:.1f}%")

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("#### Unit Scores")
            st.dataframe(
                [{"Unit": k, "Score %": round(v * 100, 1)} for k, v in result.unit_scores.items()],
                use_container_width=True,
            )
        with c2:
            st.markdown("#### Bloom Scores")
            st.dataframe(
                [{"Bloom": k, "Score %": round(v * 100, 1)} for k, v in result.bloom_scores.items()],
                use_container_width=True,
            )
        with c3:
            st.markdown("#### CO Scores")
            st.dataframe(
                [{"CO": k, "Score %": round(v * 100, 1)} for k, v in result.co_scores.items()],
                use_container_width=True,
            )

        st.markdown("#### Question-wise Scores")
        st.dataframe(
            [
                {
                    "Question": q["id"],
                    "Unit": q["unit_id"],
                    "Bloom": q["bloom_level"],
                    "Score": st.session_state.scores.get(q["id"], 0),
                    "Max": int(q.get("max_score", 5)),
                    "Reason": st.session_state.rationales.get(q["id"], ""),
                }
                for q in questions
            ],
            use_container_width=True,
        )

        st.markdown("#### Weak Areas")
        if result.weak_areas:
            st.dataframe(
                [
                    {
                        "Type": w["type"],
                        "Area": w["name"],
                        "Score %": round(w["score_ratio"] * 100, 1),
                    }
                    for w in result.weak_areas
                ],
                use_container_width=True,
            )
        else:
            st.info("No weak areas detected under current threshold.")

        st.markdown("#### Feedback")
        st.markdown(result.feedback)


def main() -> None:
    _init_state()
    st.title("Bloom's Taxonomy Assessment Agent")
    st.caption(
        "Generates unit-wise questions from course outcomes + portions (YAML driven), "
        "collects candidate scores, and identifies weak areas."
    )

    with st.sidebar:
        st.header("Configuration")
        config_path = st.text_input("Course YAML path", value=st.session_state.config_path)
        st.session_state.config_path = config_path
        abs_path = _resolve_config(config_path)
        st.caption(f"Resolved path: {abs_path}")

    try:
        config = load_course_config(_resolve_config(st.session_state.config_path))
    except Exception as e:
        st.error(f"Failed to load config: {e}")
        return

    st.markdown(
        f"### {config['course']['code']} - {config['course']['title']}\n\n"
        f"COs loaded: {len(config['course'].get('co_map', {}))}  |  "
        f"Units loaded: {len(config.get('units', []))}"
    )

    counts = _render_generation_panel(config)
    if st.button("Generate Questions", type="primary"):
        with st.spinner("Generating Bloom-mapped questions using Strands..."):
            st.session_state.questions = generate_questions(config, counts)
            st.session_state.answers = {}
            st.session_state.scores = {}
            st.session_state.rationales = {}
        st.success(f"Generated {len(st.session_state.questions)} questions.")

    if st.session_state.questions:
        default_max = int(config.get("assessment", {}).get("score_per_question", 5))
        _render_question_sheet(st.session_state.questions, default_max)
        _render_analysis(config, st.session_state.questions)


if __name__ == "__main__":
    main()
