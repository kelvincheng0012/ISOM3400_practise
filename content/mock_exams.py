"""Timed Full Mock Exam generator with authentic 40/30/30 point structure."""
from __future__ import annotations

import random
from typing import Any

from .question_bank import ALL_QUESTIONS


def build_mock_exam(paper_mode: str = "Paper A (Official-Aligned)", seed: int | None = None) -> dict[str, Any]:
    """
    Build an authentic 100-point ISOM 3400 Final Exam:
    - Section 1: 20 MCQs x 2 pts = 40 pts
    - Section 2: 6 Fill-in-the-Blank x 5 pts = 30 pts
    - Section 3: 3 Problem-Solving x 10 pts = 30 pts
    """
    mcqs = [q for q in ALL_QUESTIONS if q["section"] == 1]
    s2s = [q for q in ALL_QUESTIONS if q["section"] == 2]
    s3s = [q for q in ALL_QUESTIONS if q["section"] == 3]

    if paper_mode.startswith("Paper A"):
        s1 = [q for q in mcqs if q.get("paper") == "A"][:20]
        # Ensure exact 20 MCQs
        if len(s1) < 20:
            used = {q["id"] for q in s1}
            s1.extend([q for q in mcqs if q["id"] not in used][: 20 - len(s1)])
        s2_ids = ["S2_T2_01", "S2_T2_02", "S2_T3_01", "S2_T4_01", "S2_T6_01", "S2_T7_01"]
        s2_map = {q["id"]: q for q in s2s}
        s2 = [s2_map[qid] for qid in s2_ids]
        s3 = [q for q in s3s if q.get("paper") == "A"][:3]
    elif paper_mode.startswith("Paper B"):
        s1 = [q for q in mcqs if q.get("paper") == "B"][:20]
        if len(s1) < 20:
            used = {q["id"] for q in s1}
            s1.extend([q for q in mcqs if q["id"] not in used][: 20 - len(s1)])
        s2_ids = ["S2_T1_02", "S2_T2_03", "S2_T3_02", "S2_T5_02", "S2_T6_02", "S2_T8_01"]
        s2_map = {q["id"]: q for q in s2s}
        s2 = [s2_map[qid] for qid in s2_ids]
        s3 = [q for q in s3s if q.get("paper") == "B"][:3]
    else:
        rng = random.Random(seed)
        # Balanced random: 2 per topic = 16 + 4 random = 20 MCQs
        s1 = []
        for t in range(1, 9):
            t_mcqs = [q for q in mcqs if q["topic"] == t]
            rng.shuffle(t_mcqs)
            s1.extend(t_mcqs[:2])
        used = {q["id"] for q in s1}
        rem = [q for q in mcqs if q["id"] not in used]
        rng.shuffle(rem)
        s1.extend(rem[: 20 - len(s1)])

        s2_pool = list(s2s)
        rng.shuffle(s2_pool)
        s2 = s2_pool[:6]

        # 1 BS4 (topic 6), 1 Streamlit (topic 8), 1 Python/Pandas (topic 3 or 7)
        s3_t6 = [q for q in s3s if q["topic"] == 6]
        s3_t8 = [q for q in s3s if q["topic"] == 8]
        s3_other = [q for q in s3s if q["topic"] not in (6, 8)]
        s3 = [rng.choice(s3_t6), rng.choice(s3_t8), rng.choice(s3_other)]

    return {
        "paper_name": paper_mode,
        "section1": s1,
        "section2": s2,
        "section3": s3,
        "max_points": {
            1: sum(q["points"] for q in s1),
            2: sum(q["points"] for q in s2),
            3: sum(q["points"] for q in s3),
            "total": sum(q["points"] for q in s1 + s2 + s3),
        },
    }
