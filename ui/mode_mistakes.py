"""Mode 4: Mistake & Weak-Topic Review with Topic 1-8 mastery analytics and inline retry."""
from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from content.question_bank import ALL_QUESTIONS, QUESTIONS_BY_ID
from content.topics import TOPICS
from engine.persistence import toggle_mistake_mastered
from ui.helpers import render_question_interactive


def render_mistakes_mode(progress: dict[str, Any]) -> None:
    st.header("Mistake Bank & Weak-Topic Review")
    st.caption("Track your Topic 1–8 readiness, target weak spots, and re-solve missed questions until mastered.")

    attempts = progress.get("attempts", {})
    mistakes = progress.get("mistake_bank", {})

    # Compute Topic 1-8 mastery stats
    topic_rows = []
    for t in range(1, 9):
        t_qs = [q for q in ALL_QUESTIONS if q["topic"] == t]
        attempted = [q for q in t_qs if q["id"] in attempts]
        solved = [q for q in t_qs if attempts.get(q["id"], {}).get("last_correct", False)]
        acc = round((len(solved) / len(attempted)) * 100, 1) if attempted else 0.0
        topic_rows.append({
            "Topic": TOPICS[t]["short"],
            "Bank Questions": len(t_qs),
            "Attempted": len(attempted),
            "Solved": len(solved),
            "Accuracy %": acc,
        })

    tdf = pd.DataFrame(topic_rows)
    active_mistakes = [qid for qid, m in mistakes.items() if not m.get("mastered", False) and qid in QUESTIONS_BY_ID]
    mastered_mistakes = [qid for qid, m in mistakes.items() if m.get("mastered", False) and qid in QUESTIONS_BY_ID]

    m1, m2, m3, m4 = st.columns(4)
    total_solved = sum(1 for v in attempts.values() if v.get("last_correct"))
    m1.metric("Questions Solved", f"{total_solved} / {len(ALL_QUESTIONS)}")
    m2.metric("Active Mistakes", len(active_mistakes))
    m3.metric("Mastered Mistakes", len(mastered_mistakes))
    m4.metric("Mock Exams Completed", len(progress.get("mock_exams", [])))

    col_chart, col_tbl = st.columns([1.2, 1])
    with col_chart:
        st.subheader("Accuracy % by Topic (1–8)")
        st.bar_chart(tdf, x="Topic", y="Accuracy %")
    with col_tbl:
        st.subheader("Topic Breakdown")
        st.dataframe(tdf, width="stretch")

    # Identify weak topics
    attempted_topics = tdf[tdf["Attempted"] > 0].sort_values("Accuracy %")
    if not attempted_topics.empty:
        weak = attempted_topics.head(2)["Topic"].tolist()
        st.warning(f"**Priority Focus Topics:** {', '.join(weak)}")

    st.divider()
    st.subheader("Mistake Bank")
    view_filter = st.radio(
        "Show:",
        options=["Active Mistakes", "Mastered Mistakes", "All Recorded Mistakes"],
        horizontal=True,
        key="mistake_view_filter",
    )

    if view_filter == "Active Mistakes":
        qids = active_mistakes
    elif view_filter == "Mastered Mistakes":
        qids = mastered_mistakes
    else:
        qids = [qid for qid in mistakes if qid in QUESTIONS_BY_ID]

    if not qids:
        st.success("No items in this view! Head to **Exam-Format Drills** or **Timed Mock Exam** to keep practicing.")
        return

    chosen_qid = st.selectbox(
        "Select a missed question to retry:",
        options=qids,
        format_func=lambda qid: (
            f"{qid} — {TOPICS[QUESTIONS_BY_ID[qid]['topic']]['short']} · "
            f"{QUESTIONS_BY_ID[qid].get('title') or QUESTIONS_BY_ID[qid]['source']} "
            f"(Missed {mistakes[qid].get('wrong_count', 1)}x)"
        ),
        key="mistake_retry_select",
    )

    q = QUESTIONS_BY_ID[chosen_qid]
    meta = mistakes[chosen_qid]
    c_info, c_btn = st.columns([3, 1.3])
    c_info.caption(f"Missed **{meta.get('wrong_count', 1)}** time(s) · Last missed: {meta.get('last_wrong_at', 'N/A')} · Status: {'Mastered ✅' if meta.get('mastered') else 'Active ❌'}")
    if meta.get("mastered"):
        if c_btn.button("Re-open Mistake", key=f"reopen_{chosen_qid}"):
            toggle_mistake_mastered(progress, chosen_qid, False)
            st.rerun()
    else:
        if c_btn.button("Mark as Mastered", key=f"master_{chosen_qid}"):
            toggle_mistake_mastered(progress, chosen_qid, True)
            st.rerun()

    render_question_interactive(q, progress, key_prefix="mistake_retry", allow_hints=True, record_attempt=True)
