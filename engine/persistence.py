"""Local JSON persistence for student progress, Mistake Bank, labs, and mock exams."""
from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any


DEFAULT_STATE_PATH = Path(__file__).resolve().parent.parent / "user_progress.json"


def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def default_progress() -> dict[str, Any]:
    return {
        "version": 1,
        "attempts": {},
        "mistake_bank": {},
        "mock_exams": [],
        "active_mock_exam": None,
        "lab_completions": {},
    }


def load_progress(path: Path | None = None) -> dict[str, Any]:
    target = path or DEFAULT_STATE_PATH
    if not target.exists():
        return default_progress()
    try:
        with open(target, "r", encoding="utf-8") as f:
            data = json.load(f)
        base = default_progress()
        base.update(data)
        return base
    except Exception:
        return default_progress()


def save_progress(state: dict[str, Any], path: Path | None = None) -> None:
    target = path or DEFAULT_STATE_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
    os.replace(tmp, target)


def record_question_attempt(
    state: dict[str, Any],
    question_id: str,
    passed: bool,
    score: float,
    max_score: float,
    last_answer: Any = None,
    auto_add_mistake: bool = True,
    path: Path | None = None,
) -> dict[str, Any]:
    attempts = state.setdefault("attempts", {})
    rec = attempts.get(question_id, {
        "attempts": 0,
        "correct_count": 0,
        "last_correct": False,
        "best_score": 0.0,
        "last_score": 0.0,
        "max_score": max_score,
        "last_submitted_at": None,
        "last_answer": None,
    })
    rec["attempts"] += 1
    if passed:
        rec["correct_count"] += 1
    rec["last_correct"] = passed
    rec["last_score"] = score
    rec["best_score"] = max(float(rec.get("best_score", 0.0)), float(score))
    rec["max_score"] = max_score
    rec["last_submitted_at"] = _now_iso()
    rec["last_answer"] = last_answer
    attempts[question_id] = rec

    mistakes = state.setdefault("mistake_bank", {})
    if not passed and auto_add_mistake:
        m = mistakes.get(question_id, {
            "added_at": _now_iso(),
            "wrong_count": 0,
            "last_wrong_at": None,
            "mastered": False,
        })
        m["wrong_count"] += 1
        m["last_wrong_at"] = _now_iso()
        m["mastered"] = False
        mistakes[question_id] = m
    elif passed and question_id in mistakes:
        mistakes[question_id]["mastered"] = True
        mistakes[question_id]["mastered_at"] = _now_iso()

    save_progress(state, path=path)
    return state


def save_mock_exam_report(
    state: dict[str, Any],
    report: dict[str, Any],
    path: Path | None = None,
) -> dict[str, Any]:
    state.setdefault("mock_exams", []).append(report)
    state["active_mock_exam"] = None
    save_progress(state, path=path)
    return state


def mark_lab_status(
    state: dict[str, Any],
    lab_id: str,
    completed: bool,
    code: str = "",
    path: Path | None = None,
) -> dict[str, Any]:
    labs = state.setdefault("lab_completions", {})
    prev = labs.get(lab_id, {})
    labs[lab_id] = {
        "completed": bool(prev.get("completed", False) or completed),
        "last_run_at": _now_iso(),
        "code": code,
    }
    save_progress(state, path=path)
    return state


def toggle_mistake_mastered(
    state: dict[str, Any],
    question_id: str,
    mastered: bool,
    path: Path | None = None,
) -> dict[str, Any]:
    mistakes = state.setdefault("mistake_bank", {})
    if question_id in mistakes:
        mistakes[question_id]["mastered"] = mastered
        if mastered:
            mistakes[question_id]["mastered_at"] = _now_iso()
        save_progress(state, path=path)
    return state


def reset_progress(path: Path | None = None) -> dict[str, Any]:
    fresh = default_progress()
    save_progress(fresh, path=path)
    return fresh
