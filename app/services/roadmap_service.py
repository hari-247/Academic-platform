from __future__ import annotations

import json

from .llm_service import build_ollama_agent
from .recommendation_service import build_precat_recommendation


def generate_semester_roadmap(
    subject_title: str,
    weakest_cos: list[str],
    factors_json: dict,
) -> tuple[str, list[dict]]:
    agent = build_ollama_agent(
        "You generate end-semester academic roadmaps in markdown. "
        "Prioritize weakest COs and include 2-week milestones."
    )
    prompt = (
        f"Subject: {subject_title}\n"
        f"Weakest COs: {weakest_cos}\n"
        f"8-factor profile: {json.dumps(factors_json)}\n"
        "Return markdown roadmap with sections: Priority COs, Weekly Plan, Practice Strategy, Success Criteria."
    )
    resp = agent(prompt)
    roadmap_md = str(resp.content) if hasattr(resp, "content") else str(resp)
    _, videos = build_precat_recommendation(weakest_cos, subject_title, "SEMESTER")
    return roadmap_md, videos
