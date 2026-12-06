"""ISOM 3400 Practical Exam Studio — Main Streamlit Application."""
from __future__ import annotations

import sys
from pathlib import Path

# Ensure exam_prep_platform root is on sys.path regardless of working directory
PLATFORM_DIR = Path(__file__).resolve().parent
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

import streamlit as st

from content.labs import PYTHON_T1_T5_LABS, T6_LABS, T7_LABS
from content.question_bank import ALL_QUESTIONS
from content.topics import TOPICS
from engine.persistence import load_progress, reset_progress
from ui.mode_drills import render_drills_mode
from ui.mode_labs import render_labs_mode
from ui.mode_mistakes import render_mistakes_mode
from ui.mode_mock_exam import render_mock_exam_mode
from ui.styles import inject_styles

st.set_page_config(
    page_title="ISOM 3400 Practical Exam Studio",
    page_icon="🐍",
    layout="wide",
)
inject_styles()

if "progress_state" not in st.session_state:
    st.session_state["progress_state"] = load_progress()

progress = st.session_state["progress_state"]

with st.sidebar:
    st.title("ISOM 3400 Studio")
    st.caption("100% Offline · Practical Exam Prep")

    mode = st.radio(
        "Learning Mode:",
        [
            "1. Hands-On Practical Labs",
            "2. Exam-Format Drills",
            "3. Timed Full Mock Exam",
            "4. Mistake & Weak-Topic Review",
        ],
        key="nav_mode",
    )

    st.divider()
    attempts = progress.get("attempts", {})
    solved_cnt = sum(1 for v in attempts.values() if v.get("last_correct"))
    active_mistakes = sum(1 for m in progress.get("mistake_bank", {}).values() if not m.get("mastered", False))
    labs_done = sum(1 for v in progress.get("lab_completions", {}).values() if v.get("completed"))

    c1, c2 = st.columns(2)
    c1.metric("Solved", f"{solved_cnt}/{len(ALL_QUESTIONS)}")
    c2.metric("Mistakes", active_mistakes)
    total_labs = len(T6_LABS) + len(T7_LABS) + len(PYTHON_T1_T5_LABS) + 1
    st.caption(f"Labs Completed: **{labs_done}/{total_labs}** · Mocks Taken: **{len(progress.get('mock_exams', []))}**")

    with st.expander("Final Exam Review Guide (Topics 1–8)"):
        t_sel = st.selectbox("Topic", options=list(TOPICS.keys()), format_func=lambda t: f"T{t}: {TOPICS[t]['name']}", key="guide_topic")
        for pt in TOPICS[t_sel]["guide_points"]:
            st.markdown(f"- {pt}")

    with st.expander("Progress Data"):
        if st.button("Reset All Progress", key="reset_all_btn"):
            st.session_state["progress_state"] = reset_progress()
            for k in list(st.session_state.keys()):
                if k != "progress_state" and k != "nav_mode":
                    st.session_state.pop(k, None)
            st.rerun()

if mode.startswith("1."):
    render_labs_mode(progress)
elif mode.startswith("2."):
    render_drills_mode(progress)
elif mode.startswith("3."):
    render_mock_exam_mode(progress)
else:
    render_mistakes_mode(progress)
