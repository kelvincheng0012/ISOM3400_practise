"""Mode 2: Exam-Format Drills filterable by Topic (1-8), Section (1-3), Source, and Status."""
from __future__ import annotations

from typing import Any
import streamlit as st

from content.question_bank import filter_questions
from content.topics import SOURCES, TOPICS
from ui.helpers import render_question_interactive


def render_drills_mode(progress: dict[str, Any]) -> None:
    st.header("Exam-Format Drills")
    st.caption("Practice by Topic (1–8), Exam Section (MCQ / Fill-in-Blank / Problem-Solving), and Source with progressive hints.")

    with st.expander("Filter Questions", expanded=True):
        c1, c2, c3, c4 = st.columns([1.4, 1.3, 1.3, 1.0])
        sel_topics = c1.multiselect(
            "Topics (1–8)",
            options=list(TOPICS.keys()),
            default=[],
            format_func=lambda t: f"Topic {t}: {TOPICS[t]['name']}",
            key="drill_filter_topics",
        )
        sel_sections = c2.multiselect(
            "Exam Section",
            options=[1, 2, 3],
            default=[],
            format_func=lambda s: {1: "Section 1 · MCQ", 2: "Section 2 · Fill-in-Blank", 3: "Section 3 · Problem-Solving"}[s],
            key="drill_filter_sections",
        )
        sel_sources = c3.multiselect(
            "Material Source",
            options=SOURCES,
            default=[],
            key="drill_filter_sources",
        )
        status_filter = c4.selectbox(
            "Status",
            options=["All", "Unanswered", "Needs Review / Missed", "Solved"],
            key="drill_filter_status",
        )

    candidates = filter_questions(
        topics=sel_topics or None,
        sections=sel_sections or None,
        sources=sel_sources or None,
    )
    attempts = progress.get("attempts", {})
    mistakes = progress.get("mistake_bank", {})

    if status_filter == "Unanswered":
        candidates = [q for q in candidates if q["id"] not in attempts]
    elif status_filter == "Needs Review / Missed":
        candidates = [
            q for q in candidates
            if (q["id"] in mistakes and not mistakes[q["id"]].get("mastered", False))
            or (q["id"] in attempts and not attempts[q["id"]].get("last_correct", False))
        ]
    elif status_filter == "Solved":
        candidates = [q for q in candidates if attempts.get(q["id"], {}).get("last_correct", False)]

    if not candidates:
        st.info("No questions match your current filters. Adjust the filters above.")
        return

    if "drill_idx" not in st.session_state:
        st.session_state.drill_idx = 0
    if st.session_state.drill_idx >= len(candidates):
        st.session_state.drill_idx = 0

    nav1, nav2, nav3 = st.columns([1, 3.2, 1])
    with nav1:
        if st.button("← Previous", disabled=st.session_state.drill_idx == 0, key="drill_prev"):
            st.session_state.drill_idx -= 1
            st.rerun()
    with nav2:
        labels = [
            f"[{i + 1}/{len(candidates)}] {q['id']} — {TOPICS[q['topic']]['short']} ({q.get('title') or q['source']})"
            for i, q in enumerate(candidates)
        ]
        chosen_idx = st.selectbox(
            "Jump to question:",
            options=list(range(len(candidates))),
            index=st.session_state.drill_idx,
            format_func=lambda i: labels[i],
            label_visibility="collapsed",
            key="drill_jump_select",
        )
        if chosen_idx != st.session_state.drill_idx:
            st.session_state.drill_idx = chosen_idx
            st.rerun()
    with nav3:
        if st.button("Next →", disabled=st.session_state.drill_idx >= len(candidates) - 1, key="drill_next"):
            st.session_state.drill_idx += 1
            st.rerun()

    st.divider()
    current_q = candidates[st.session_state.drill_idx]
    render_question_interactive(current_q, progress, key_prefix="drill", allow_hints=True, record_attempt=True)
