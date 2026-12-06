"""Hybrid grading engine for MCQ, Section 2 Fill-in-the-Blank, and Section 3 Problem-Solving."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .sandbox import splice_blanks


@dataclass
class GradeResult:
    passed: bool
    score: float
    max_score: float
    passed_cases: int = 0
    total_cases: int = 0
    case_details: list[dict[str, Any]] = field(default_factory=list)
    stdout: str = ""
    error: str | None = None
    executed_code: str = ""
    feedback: str = ""


def grade_mcq(question: dict[str, Any], selected_idx: int | None) -> GradeResult:
    max_pts = float(question.get("points", 2))
    if selected_idx is None:
        return GradeResult(
            passed=False,
            score=0.0,
            max_score=max_pts,
            feedback="No option selected.",
        )
    correct = int(question["correct_index"])
    is_ok = selected_idx == correct
    return GradeResult(
        passed=is_ok,
        score=max_pts if is_ok else 0.0,
        max_score=max_pts,
        passed_cases=1 if is_ok else 0,
        total_cases=1,
        feedback="Correct!" if is_ok else f"Incorrect. Correct option: {chr(65 + correct)}.",
    )


def grade_code_question(
    question: dict[str, Any],
    mode: str = "blanks",
    blanks: dict[str, str] | None = None,
    full_code: str | None = None,
) -> GradeResult:
    """
    Hybrid execution grader:
    - mode == 'blanks': splices blanks into question['template'] and runs question['evaluator'](code)
    - mode == 'scratch': runs full_code directly against question['evaluator'](code)
    Awards proportional partial credit when multiple test cases exist (or full points if all pass).
    """
    max_pts = float(question.get("points", 5))
    if mode == "blanks":
        template = question.get("template", "")
        code, splice_err = splice_blanks(template, blanks or {})
        if splice_err:
            return GradeResult(
                passed=False,
                score=0.0,
                max_score=max_pts,
                error=splice_err,
                feedback=splice_err,
            )
    else:
        code = (full_code or "").strip()
        if not code:
            return GradeResult(
                passed=False,
                score=0.0,
                max_score=max_pts,
                error="Code editor is empty.",
                feedback="Please write your Python solution before checking.",
            )

    evaluator = question["evaluator"]
    eval_out = evaluator(code)

    case_details: list[dict[str, Any]] = eval_out.get("cases", [])
    total = len(case_details)
    passed_cnt = sum(1 for c in case_details if c.get("passed"))
    all_passed = total > 0 and passed_cnt == total and not eval_out.get("fatal_error")

    if total > 0:
        # Proportional partial credit rounded to 0.5 pts
        raw_score = max_pts * (passed_cnt / total)
        score = round(raw_score * 2) / 2
    else:
        score = max_pts if all_passed else 0.0

    if all_passed:
        score = max_pts

    return GradeResult(
        passed=all_passed,
        score=score,
        max_score=max_pts,
        passed_cases=passed_cnt,
        total_cases=total,
        case_details=case_details,
        stdout=eval_out.get("stdout", ""),
        error=eval_out.get("fatal_error"),
        executed_code=code,
        feedback=eval_out.get("summary", f"Passed {passed_cnt}/{total} test cases."),
    )
