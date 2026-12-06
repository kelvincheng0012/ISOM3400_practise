"""Mode 3: Timed Full Mock Exam (40 pts MCQ / 30 pts Fill-in-Blank / 30 pts Problem-Solving)."""
from __future__ import annotations

import re
import time
from datetime import datetime
from typing import Any

import pandas as pd
import streamlit as st

from content.mock_exams import build_mock_exam
from content.topics import TOPICS
from engine.grading import grade_code_question, grade_mcq
from engine.persistence import record_question_attempt, save_mock_exam_report, save_progress
from ui.helpers import render_context_inspector, render_grade_feedback, render_question_badges


def _format_hms(seconds: float) -> str:
    sec = max(0, int(seconds))
    h = sec // 3600
    m = (sec % 3600) // 60
    s = sec % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


@st.fragment(run_every=1)
def _render_live_timer(start_ts: float, limit_sec: int) -> None:
    elapsed = time.time() - start_ts
    remaining = limit_sec - elapsed
    css_cls = "timer-box timer-warn" if remaining <= 300 else "timer-box"
    status = "TIME EXPIRED — Submit your exam below" if remaining <= 0 else f"Time Remaining: {_format_hms(remaining)}"
    st.markdown(
        f'<div class="{css_cls}">⏱️ {status} &nbsp;|&nbsp; Elapsed: {_format_hms(elapsed)} &nbsp;|&nbsp; Hints Locked Until Submission</div>',
        unsafe_allow_html=True,
    )


def _grade_entire_exam(exam: dict[str, Any], start_ts: float, limit_min: int, progress: dict[str, Any]) -> dict[str, Any]:
    s1_results = []
    s2_results = []
    s3_results = []

    # Section 1
    for q in exam["section1"]:
        qid = q["id"]
        choice = st.session_state.get(f"mock_mcq_{qid}")
        res = grade_mcq(q, choice)
        record_question_attempt(progress, qid, res.passed, res.score, res.max_score, last_answer=choice, auto_add_mistake=True)
        s1_results.append((q, res))

    # Section 2
    for q in exam["section2"]:
        qid = q["id"]
        blank_keys = sorted(set(re.findall(r"___(\d+)___", q["template"])), key=int)
        blanks = {bk: st.session_state.get(f"mock_blank_{qid}_{bk}", "") for bk in blank_keys}
        res = grade_code_question(q, mode="blanks", blanks=blanks)
        record_question_attempt(progress, qid, res.passed, res.score, res.max_score, last_answer={"mode": "blanks", "blanks": blanks}, auto_add_mistake=True)
        s2_results.append((q, res))

    # Section 3
    for q in exam["section3"]:
        qid = q["id"]
        mode_label = st.session_state.get(f"mock_mode_{qid}", "Exam Blank Mode")
        mode = "blanks" if mode_label == "Exam Blank Mode" else "scratch"
        blank_keys = sorted(set(re.findall(r"___(\d+)___", q["template"])), key=int)
        blanks = {bk: st.session_state.get(f"mock_blank_{qid}_{bk}", "") for bk in blank_keys}
        full_code = st.session_state.get(f"mock_scratch_{qid}", "")
        res = grade_code_question(q, mode=mode, blanks=blanks, full_code=full_code)
        record_question_attempt(progress, qid, res.passed, res.score, res.max_score, last_answer={"mode": mode, "blanks": blanks, "full_code": full_code}, auto_add_mistake=True)
        s3_results.append((q, res))

    sec_scores = {
        "1": sum(r.score for _, r in s1_results),
        "2": sum(r.score for _, r in s2_results),
        "3": sum(r.score for _, r in s3_results),
    }
    total_score = sec_scores["1"] + sec_scores["2"] + sec_scores["3"]

    topic_totals: dict[int, dict[str, float]] = {t: {"earned": 0.0, "max": 0.0} for t in range(1, 9)}
    for q, r in s1_results + s2_results + s3_results:
        topic_totals[q["topic"]]["earned"] += r.score
        topic_totals[q["topic"]]["max"] += r.max_score

    report = {
        "exam_id": f"MOCK_{int(time.time())}",
        "paper_name": exam["paper_name"],
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "duration_limit_min": limit_min,
        "elapsed_sec": int(time.time() - start_ts),
        "total_score": total_score,
        "max_score": exam["max_points"]["total"],
        "section_scores": sec_scores,
        "topic_scores": {str(k): v for k, v in topic_totals.items()},
        "items": [
            {
                "id": q["id"],
                "section": q["section"],
                "topic": q["topic"],
                "score": r.score,
                "max_score": r.max_score,
                "passed": r.passed,
                "feedback": r.feedback,
            }
            for q, r in s1_results + s2_results + s3_results
        ],
    }
    save_mock_exam_report(progress, report)
    st.session_state["mock_last_detailed"] = {
        "report": report,
        "s1": s1_results,
        "s2": s2_results,
        "s3": s3_results,
    }
    return report


def _render_report_view(detailed: dict[str, Any]) -> None:
    report = detailed["report"]
    st.success(f"Mock Exam Submitted — **{report['paper_name']}**")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Score", f"{report['total_score']:.1f} / {report['max_score']}")
    m2.metric("Section 1 (MCQ)", f"{report['section_scores']['1']:.1f} / 40")
    m3.metric("Section 2 (Fill-Blank)", f"{report['section_scores']['2']:.1f} / 30")
    m4.metric("Section 3 (Problem-Solving)", f"{report['section_scores']['3']:.1f} / 30")

    st.caption(f"Time taken: {_format_hms(report['elapsed_sec'])} / {report['duration_limit_min']} min. Missed items have been saved to your Mistake Bank.")

    topic_rows = []
    for t_str, vals in report["topic_scores"].items():
        t = int(t_str)
        mx = vals["max"]
        pct = round((vals["earned"] / mx) * 100, 1) if mx > 0 else 0.0
        topic_rows.append({"Topic": TOPICS[t]["short"], "Earned": vals["earned"], "Max": mx, "Accuracy %": pct})
    tdf = pd.DataFrame(topic_rows)
    st.subheader("Topic 1–8 Performance Breakdown")
    st.bar_chart(tdf, x="Topic", y="Accuracy %")
    st.dataframe(tdf, width="stretch")

    st.subheader("Item-by-Item Review (Walkthroughs Now Unlocked)")
    for sec_num, pairs in [(1, detailed["s1"]), (2, detailed["s2"]), (3, detailed["s3"])]:
        with st.expander(f"Section {sec_num} Review", expanded=(sec_num != 1)):
            for idx, (q, res) in enumerate(pairs, 1):
                icon = "✅" if res.passed else "❌"
                st.markdown(f"**{icon} Q{idx} ({q['id']} · {TOPICS[q['topic']]['short']} · {res.score:.1f}/{res.max_score:.1f} pts)**")
                st.markdown(q["prompt"])
                render_grade_feedback(
                    res,
                    show_explanation=True,
                    explanation=q.get("explanation", ""),
                    ref_code=q.get("reference_code", ""),
                )
                st.divider()

    if st.button("Start Another Mock Exam", type="primary", key="mock_restart_btn"):
        st.session_state.pop("mock_last_detailed", None)
        st.rerun()


def _clear_mock_widget_keys() -> None:
    for k in list(st.session_state.keys()):
        if k.startswith(("mock_mcq_", "mock_blank_", "mock_scratch_", "mock_mode_")):
            st.session_state.pop(k, None)


def render_mock_exam_mode(progress: dict[str, Any]) -> None:
    st.header("Timed Full Mock Exam")
    st.caption("Authentic 100-point structure: 40 pts MCQ (20×2) · 30 pts Fill-in-Blank (6×5) · 30 pts Problem-Solving (3×10). Strict exam mode locks hints until submission.")

    if "mock_last_detailed" in st.session_state and not st.session_state.get("active_mock_obj"):
        _render_report_view(st.session_state["mock_last_detailed"])
        return

    # Restore from persisted progress if browser reloaded mid-exam
    if "active_mock_obj" not in st.session_state and progress.get("active_mock_exam"):
        saved = progress["active_mock_exam"]
        st.session_state["active_mock_obj"] = build_mock_exam(saved["paper_name"], seed=saved.get("seed"))
        st.session_state["active_mock_start"] = saved["start_ts"]
        st.session_state["active_mock_limit_min"] = saved["limit_min"]

    if "active_mock_obj" not in st.session_state:
        c1, c2 = st.columns(2)
        paper = c1.selectbox(
            "Select Exam Paper:",
            ["Paper A (Official-Aligned)", "Paper B (Business Scenarios)", "Balanced Random Exam"],
            key="mock_paper_select",
        )
        duration = c2.radio("Time Limit:", [90, 120], format_func=lambda m: f"{m} minutes", horizontal=True, index=1, key="mock_dur_select")

        st.info(
            "**Exam Rules:**\n"
            "- Hints, explanations, and reference solutions are **disabled** until you submit.\n"
            "- Section 2 & 3 code runs through the real Hybrid Execution Grader upon submission.\n"
            "- All missed questions are automatically added to your **Mistake Bank**."
        )
        if st.button("Begin Timed Mock Exam", type="primary", key="mock_start_btn"):
            _clear_mock_widget_keys()
            seed = int(time.time())
            exam = build_mock_exam(paper, seed=seed)
            start_ts = time.time()
            st.session_state["active_mock_obj"] = exam
            st.session_state["active_mock_start"] = start_ts
            st.session_state["active_mock_limit_min"] = duration
            st.session_state.pop("mock_last_detailed", None)
            progress["active_mock_exam"] = {
                "paper_name": paper,
                "seed": seed,
                "start_ts": start_ts,
                "limit_min": duration,
            }
            save_progress(progress)
            st.rerun()

        if progress.get("mock_exams"):
            st.divider()
            st.subheader("Past Mock Exam Attempts")
            hist = [
                {
                    "Date": m["timestamp"],
                    "Paper": m["paper_name"],
                    "Score": f"{m['total_score']:.1f} / {m['max_score']}",
                    "Sec 1": f"{m['section_scores']['1']:.1f}/40",
                    "Sec 2": f"{m['section_scores']['2']:.1f}/30",
                    "Sec 3": f"{m['section_scores']['3']:.1f}/30",
                    "Duration": _format_hms(m["elapsed_sec"]),
                }
                for m in reversed(progress["mock_exams"])
            ]
            st.dataframe(pd.DataFrame(hist), width="stretch")
        return

    # ---------------- ACTIVE EXAM ----------------
    exam = st.session_state["active_mock_obj"]
    start_ts = st.session_state["active_mock_start"]
    limit_min = st.session_state["active_mock_limit_min"]

    _render_live_timer(start_ts, limit_min * 60)

    tab_s1, tab_s2, tab_s3, tab_sub = st.tabs([
        "Section 1: MCQ (40 pts)",
        "Section 2: Fill-in-Blank (30 pts)",
        "Section 3: Problem-Solving (30 pts)",
        "Review & Submit",
    ])

    with tab_s1:
        for i, q in enumerate(exam["section1"], 1):
            st.markdown(f"#### Question {i} ({q['points']} pts)")
            render_question_badges(q)
            st.markdown(q["prompt"])
            opt_labels = [f"{chr(65 + idx)}. {opt}" for idx, opt in enumerate(q["options"])]
            st.radio(
                "Answer:",
                options=list(range(len(opt_labels))),
                format_func=lambda idx, lbls=opt_labels: lbls[idx],
                index=None,
                key=f"mock_mcq_{q['id']}",
            )
            st.divider()

    with tab_s2:
        for i, q in enumerate(exam["section2"], 1):
            st.markdown(f"#### Question {i}: {q.get('title', q['id'])} ({q['points']} pts)")
            render_question_badges(q)
            st.markdown(q["prompt"])
            render_context_inspector(q)
            pretty = re.sub(r"___(\d+)___", r"[ Blank \1 ]", q["template"])
            st.code(pretty, language="python")
            blank_keys = sorted(set(re.findall(r"___(\d+)___", q["template"])), key=int)
            blank_labels = q.get("blank_labels", {})
            cols = st.columns(2) if len(blank_keys) > 1 else [st.container()]
            for idx, bk in enumerate(blank_keys):
                lbl = f"Blank {bk}" + (f" — {blank_labels[bk]}" if bk in blank_labels else "")
                cols[idx % len(cols)].text_input(lbl, key=f"mock_blank_{q['id']}_{bk}")
            st.divider()

    with tab_s3:
        for i, q in enumerate(exam["section3"], 1):
            st.markdown(f"#### Problem {i}: {q.get('title', q['id'])} ({q['points']} pts)")
            render_question_badges(q)
            st.markdown(q["prompt"])
            render_context_inspector(q)
            mode_choice = st.radio(
                "Coding Mode:",
                options=["Exam Blank Mode", "From-Scratch Mode"],
                horizontal=True,
                key=f"mock_mode_{q['id']}",
            )
            if mode_choice == "Exam Blank Mode":
                pretty = re.sub(r"___(\d+)___", r"[ Blank \1 ]", q["template"])
                st.code(pretty, language="python")
                blank_keys = sorted(set(re.findall(r"___(\d+)___", q["template"])), key=int)
                blank_labels = q.get("blank_labels", {})
                cols = st.columns(2) if len(blank_keys) > 1 else [st.container()]
                for idx, bk in enumerate(blank_keys):
                    lbl = f"Blank {bk}" + (f" — {blank_labels[bk]}" if bk in blank_labels else "")
                    cols[idx % len(cols)].text_input(lbl, key=f"mock_blank_{q['id']}_{bk}")
            else:
                st.text_area(
                    "Write your complete Python solution:",
                    value=q.get("scratch_starter", ""),
                    height=240,
                    key=f"mock_scratch_{q['id']}",
                )
            st.divider()

    with tab_sub:
        st.subheader("Exam Completion Summary")
        s1_done = sum(1 for q in exam["section1"] if st.session_state.get(f"mock_mcq_{q['id']}") is not None)
        s2_done = sum(
            1 for q in exam["section2"]
            if all(st.session_state.get(f"mock_blank_{q['id']}_{bk}", "").strip() for bk in set(re.findall(r"___(\d+)___", q["template"])))
        )
        s3_done = 0
        for q in exam["section3"]:
            if st.session_state.get(f"mock_mode_{q['id']}", "Exam Blank Mode") == "Exam Blank Mode":
                if all(st.session_state.get(f"mock_blank_{q['id']}_{bk}", "").strip() for bk in set(re.findall(r"___(\d+)___", q["template"]))):
                    s3_done += 1
            elif st.session_state.get(f"mock_scratch_{q['id']}", "").strip():
                s3_done += 1

        c1, c2, c3 = st.columns(3)
        c1.metric("Section 1 Answered", f"{s1_done} / {len(exam['section1'])}")
        c2.metric("Section 2 Answered", f"{s2_done} / {len(exam['section2'])}")
        c3.metric("Section 3 Answered", f"{s3_done} / {len(exam['section3'])}")

        b1, b2 = st.columns([1.6, 3])
        if b1.button("Submit & Grade Full Exam", type="primary", key="mock_submit_btn"):
            _grade_entire_exam(exam, start_ts, limit_min, progress)
            st.session_state.pop("active_mock_obj", None)
            st.session_state.pop("active_mock_start", None)
            st.session_state.pop("active_mock_limit_min", None)
            st.rerun()
        if b2.button("Abandon Exam Without Grading", key="mock_abort_btn"):
            _clear_mock_widget_keys()
            progress["active_mock_exam"] = None
            save_progress(progress)
            st.session_state.pop("active_mock_obj", None)
            st.session_state.pop("active_mock_start", None)
            st.session_state.pop("active_mock_limit_min", None)
            st.rerun()
