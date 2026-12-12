from __future__ import annotations

from typing import Any


def compute_risk_status(pre_cat_percent: float, cat_percent: float, threshold: float = 60.0) -> str:
    if cat_percent < pre_cat_percent:
        return "HIGH_RISK"
    if cat_percent > pre_cat_percent and cat_percent < threshold:
        return "SLOW_PROGRESS"
    if cat_percent >= threshold:
        return "ON_TRACK"
    return "WATCHLIST"


def cat_cycle_split_ok(cycle: str, co_marks: dict[str, float]) -> tuple[bool, str]:
    cycle = cycle.upper()
    if cycle == "CAT1":
        valid = co_marks.get("CO1", 0) <= 30 and co_marks.get("CO2", 0) <= 30 and co_marks.get("CO3", 0) <= 15
        return valid, "CAT1 expects CO1<=30, CO2<=30, CO3<=15"
    if cycle == "CAT2":
        valid = co_marks.get("CO3", 0) <= 15 and co_marks.get("CO4", 0) <= 30 and co_marks.get("CO5", 0) <= 30
        return valid, "CAT2 expects CO3<=15, CO4<=30, CO5<=30"
    return False, "Cycle must be CAT1 or CAT2"


def build_risk_markdown(
    cycle: str,
    pre_cat_percent: float,
    cat_percent: float,
    status: str,
    weak_cos: list[str],
) -> str:
    delta = cat_percent - pre_cat_percent
    trend = "improved" if delta >= 0 else "dropped"
    lines = [
        f"## {cycle} Risk Analysis",
        f"- Pre-CAT score: {pre_cat_percent:.1f}%",
        f"- CAT score: {cat_percent:.1f}%",
        f"- Trend: {trend} ({delta:+.1f}%)",
        f"- Risk Status: **{status}**",
        "",
        "Weak COs still requiring focus:",
        *[f"- {co}" for co in weak_cos],
    ]
    return "\n".join(lines)


def build_8_factor_payload(cat1: dict[str, Any] | None, cat2: dict[str, Any] | None) -> dict[str, Any]:
    return {
        "CAT1": cat1 or {},
        "CAT2": cat2 or {},
    }
