"""Unified question bank indexing Section 1, Section 2, and Section 3 items."""
from __future__ import annotations

from typing import Any

from .coding_bank import SECTION2_QUESTIONS, SECTION3_QUESTIONS
from .evaluators import EVALUATORS
from .mcq_bank import MCQ_QUESTIONS


def _hydrate(item: dict[str, Any]) -> dict[str, Any]:
    copy_item = dict(item)
    ev_key = copy_item.get("evaluator_key")
    if ev_key:
        copy_item["evaluator"] = EVALUATORS[ev_key]
    return copy_item


ALL_QUESTIONS: list[dict[str, Any]] = (
    [_hydrate(q) for q in MCQ_QUESTIONS]
    + [_hydrate(q) for q in SECTION2_QUESTIONS]
    + [_hydrate(q) for q in SECTION3_QUESTIONS]
)

QUESTIONS_BY_ID: dict[str, dict[str, Any]] = {q["id"]: q for q in ALL_QUESTIONS}


def filter_questions(
    topics: list[int] | None = None,
    sections: list[int] | None = None,
    sources: list[str] | None = None,
) -> list[dict[str, Any]]:
    res = ALL_QUESTIONS
    if topics:
        t_set = set(topics)
        res = [q for q in res if q["topic"] in t_set]
    if sections:
        s_set = set(sections)
        res = [q for q in res if q["section"] in s_set]
    if sources:
        src_set = set(sources)
        res = [q for q in res if q["source"] in src_set]
    return res
