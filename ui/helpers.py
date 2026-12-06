"""Shared UI components for rendering questions, hints, inspectors, and live code previews."""
from __future__ import annotations

import re
from typing import Any

import streamlit as st

from content.topics import TOPICS
from data.datasets import DATASET_CATALOG
from data.html_fixtures import HTML_FIXTURE_CATALOG
from engine.grading import GradeResult, grade_code_question, grade_mcq
from engine.persistence import record_question_attempt
from engine.sandbox import execute_code, splice_blanks


def render_question_badges(q: dict[str, Any], attempt_rec: dict[str, Any] | None = None) -> None:
    sec_label = {1: "Section 1 · MCQ", 2: "Section 2 · Fill-in-Blank", 3: "Section 3 · Problem-Solving"}[q["section"]]
    topic_label = TOPICS[q["topic"]]["short"]
    pts_label = f"{q['points']} pts"
    status_html = ""
    if attempt_rec:
        if attempt_rec.get("last_correct"):
            status_html = '<span class="studio-badge badge-pass">Solved</span>'
        else:
            status_html = '<span class="studio-badge badge-fail">Needs Review</span>'
    st.markdown(
        f'<span class="studio-badge badge-section">{sec_label}</span>'
        f'<span class="studio-badge badge-topic">{topic_label}</span>'
        f'<span class="studio-badge badge-source">{q["source"]}</span>'
        f'<span class="studio-badge badge-pts">{pts_label}</span>'
        f"{status_html}",
        unsafe_allow_html=True,
    )


def render_context_inspector(q: dict[str, Any]) -> None:
    fixture_key = q.get("fixture_key")
    dataset_key = q.get("dataset_key")
    if fixture_key and fixture_key in HTML_FIXTURE_CATALOG:
        title, html_str = HTML_FIXTURE_CATALOG[fixture_key]
        with st.expander(f"HTML Inspector — {title}", expanded=False):
            tab_code, tab_preview = st.tabs(["HTML Source (DevTools View)", "Rendered Preview"])
            with tab_code:
                st.code(html_str, language="html")
            with tab_preview:
                st.components.v1.html(html_str, height=280, scrolling=True)
    if dataset_key and dataset_key in DATASET_CATALOG:
        fname, desc, loader = DATASET_CATALOG[dataset_key]
        with st.expander(f"Dataset Inspector — {fname} ({desc})", expanded=False):
            df = loader()
            st.caption(f"Shape: `{df.shape[0]} rows × {df.shape[1]} columns` | Columns: `{list(df.columns)}`")
            st.dataframe(df.head(12), width="stretch")


def render_progressive_hints(q: dict[str, Any], key_prefix: str) -> None:
    hints = q.get("hints", [])
    if not hints:
        return
    level_key = f"{key_prefix}_hint_level_{q['id']}"
    if level_key not in st.session_state:
        st.session_state[level_key] = 0

    col_h1, col_h2, _ = st.columns([1.4, 1.4, 3])
    with col_h1:
        if st.button("Show Next Hint", key=f"{key_prefix}_next_hint_{q['id']}", disabled=st.session_state[level_key] >= len(hints)):
            st.session_state[level_key] += 1
    with col_h2:
        if st.button("Hide Hints", key=f"{key_prefix}_hide_hint_{q['id']}", disabled=st.session_state[level_key] == 0):
            st.session_state[level_key] = 0

    labels = ["Hint 1 · Concept Nudge", "Hint 2 · Syntax Clue", "Hint 3 · Full Walkthrough"]
    for idx in range(st.session_state[level_key]):
        st.info(f"**{labels[idx]}:** {hints[idx]}")


def render_grade_feedback(res: GradeResult, show_explanation: bool = True, explanation: str = "", ref_code: str = "") -> None:
    if res.passed:
        st.success(f"Passed! Score: **{res.score:.1f} / {res.max_score:.1f}** ({res.feedback})")
    else:
        st.error(f"Score: **{res.score:.1f} / {res.max_score:.1f}** — {res.feedback}")

    if res.error:
        st.code(res.error, language="text")
    if res.stdout:
        with st.expander("Captured stdout", expanded=True):
            st.code(res.stdout, language="text")
    if res.case_details:
        for c in res.case_details:
            icon = "✅" if c["passed"] else "❌"
            msg = f"{icon} **{c['name']}**"
            if not c["passed"] and (c.get("expected") or c.get("actual") or c.get("detail")):
                details = []
                if c.get("expected"):
                    details.append(f"Expected: `{c['expected']}`")
                if c.get("actual"):
                    details.append(f"Got: `{c['actual']}`")
                if c.get("detail"):
                    details.append(c["detail"])
                msg += " — " + " | ".join(details)
            st.markdown(msg)

    if show_explanation:
        if explanation:
            st.info(f"**Explanation:** {explanation}")
        if ref_code:
            with st.expander("View Reference Solution", expanded=False):
                st.code(ref_code, language="python")


_WIDGET_METHODS = {
    "selectbox", "radio", "multiselect", "pills", "slider",
    "number_input", "text_input", "text_area", "checkbox",
    "toggle", "button", "form_submit_button",
}


class LiveStProxy:
    """Delegates to real `st` while ignoring duplicate `set_page_config` and auto-keying keyless widgets."""

    def __init__(self, real_st: Any, prefix: str = "live_prev", counter: list[int] | None = None):
        self._st = real_st
        self._prefix = prefix
        self._counter = counter if counter is not None else [0]

    def set_page_config(self, *args, **kwargs) -> None:
        return None

    def _wrap_widget(self, name: str, fn: Any) -> Any:
        def wrapped(*args, **kwargs):
            if "key" not in kwargs or kwargs["key"] is None:
                self._counter[0] += 1
                kwargs["key"] = f"__proxy_{self._prefix}_{name}_{self._counter[0]}"
            return fn(*args, **kwargs)
        return wrapped

    @property
    def sidebar(self) -> "LiveStProxy":
        return LiveStProxy(self._st.sidebar, prefix=f"{self._prefix}_sb", counter=self._counter)

    def columns(self, *args, **kwargs):
        cols = self._st.columns(*args, **kwargs)
        return [LiveStProxy(c, prefix=f"{self._prefix}_c{i}", counter=self._counter) for i, c in enumerate(cols)]

    def container(self, *args, **kwargs):
        return LiveStProxy(self._st.container(*args, **kwargs), prefix=f"{self._prefix}_cnt", counter=self._counter)

    def expander(self, *args, **kwargs):
        return LiveStProxy(self._st.expander(*args, **kwargs), prefix=f"{self._prefix}_exp", counter=self._counter)

    def __enter__(self):
        self._st.__enter__()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        return self._st.__exit__(exc_type, exc_val, exc_tb)

    def __getattr__(self, name: str) -> Any:
        attr = getattr(self._st, name)
        if name in _WIDGET_METHODS and callable(attr):
            return self._wrap_widget(name, attr)
        return attr


def render_live_streamlit_preview(code: str, q: dict[str, Any]) -> None:
    """Runs student's Topic 8 Streamlit code using the real `st` module inside a bordered box."""
    extra: dict[str, Any] = {"st": LiveStProxy(st, prefix=f"prev_{q['id']}")}
    if q.get("dataset_key") == "penguins":
        extra["penguins_df"] = DATASET_CATALOG["penguins"][2]()
    elif q.get("dataset_key") == "stocks":
        extra["stocks"] = DATASET_CATALOG["stocks"][2]()

    with st.container(border=True):
        st.caption("Live Streamlit App Preview")
        res = execute_code(code, extra_globals=extra)
        if not res.success:
            st.error("Preview Error:")
            st.code(res.error or "", language="text")


def render_question_interactive(
    q: dict[str, Any],
    progress: dict[str, Any],
    key_prefix: str = "drill",
    allow_hints: bool = True,
    record_attempt: bool = True,
) -> dict[str, Any]:
    """
    Renders any Section 1, 2, or 3 question in Drill or Mistake-Review mode.
    Returns the latest GradeResult dict (if submitted) or current input state.
    """
    qid = q["id"]
    attempt_rec = progress.get("attempts", {}).get(qid)
    render_question_badges(q, attempt_rec)
    if q.get("title"):
        st.markdown(f"### {q['title']}")
    st.markdown(q["prompt"])

    render_context_inspector(q)

    result_state_key = f"{key_prefix}_result_{qid}"

    # ---------------- SECTION 1: MCQ ----------------
    if q["section"] == 1:
        opt_labels = [f"{chr(65 + i)}. {opt}" for i, opt in enumerate(q["options"])]
        choice = st.radio(
            "Select your answer:",
            options=list(range(len(opt_labels))),
            format_func=lambda idx: opt_labels[idx],
            index=None,
            key=f"{key_prefix}_mcq_{qid}",
        )
        col_btn, _ = st.columns([1.2, 4])
        if col_btn.button("Check Answer", type="primary", key=f"{key_prefix}_chk_{qid}"):
            res = grade_mcq(q, choice)
            st.session_state[result_state_key] = res
            if record_attempt:
                record_question_attempt(
                    progress, qid, res.passed, res.score, res.max_score,
                    last_answer=choice,
                )

        if result_state_key in st.session_state:
            render_grade_feedback(
                st.session_state[result_state_key],
                show_explanation=allow_hints,
                explanation=q.get("explanation", ""),
            )
        if allow_hints:
            render_progressive_hints(q, key_prefix)
        return {"mcq_choice": choice}

    # ---------------- SECTION 2 & 3: HYBRID CODE ----------------
    mode = "blanks"
    if q["section"] == 3:
        mode_choice = st.radio(
            "Coding Mode:",
            options=["Exam Blank Mode", "From-Scratch Mode"],
            horizontal=True,
            key=f"{key_prefix}_mode_{qid}",
        )
        mode = "blanks" if mode_choice == "Exam Blank Mode" else "scratch"

    blanks_values: dict[str, str] = {}
    full_code_val = ""

    if mode == "blanks":
        st.markdown("**Exam Code Template:**")
        # Show readable template replacing ___1___ with [ Blank 1 ]
        pretty = re.sub(r"___(\d+)___", r"[ Blank \1 ]", q["template"])
        st.code(pretty, language="python")

        blank_keys = sorted(set(re.findall(r"___(\d+)___", q["template"])), key=int)
        blank_labels = q.get("blank_labels", {})
        cols = st.columns(2) if len(blank_keys) > 1 else [st.container()]
        for idx, bkey in enumerate(blank_keys):
            target_col = cols[idx % len(cols)]
            label = f"Blank {bkey}" + (f" — {blank_labels[bkey]}" if bkey in blank_labels else "")
            blanks_values[bkey] = target_col.text_input(
                label,
                key=f"{key_prefix}_blank_{qid}_{bkey}",
                placeholder="Enter single-line Python code...",
            )
    else:
        full_code_val = st.text_area(
            "Write your complete Python solution:",
            value=q.get("scratch_starter", ""),
            height=260,
            key=f"{key_prefix}_scratch_{qid}",
        )

    btn_cols = st.columns([1.4, 1.8, 3])
    if btn_cols[0].button("Run & Grade", type="primary", key=f"{key_prefix}_run_{qid}"):
        res = grade_code_question(q, mode=mode, blanks=blanks_values, full_code=full_code_val)
        st.session_state[result_state_key] = res
        if record_attempt:
            record_question_attempt(
                progress, qid, res.passed, res.score, res.max_score,
                last_answer={"mode": mode, "blanks": blanks_values, "full_code": full_code_val},
            )

    if q["topic"] == 8 and allow_hints:
        if btn_cols[1].button("Render Live Preview", key=f"{key_prefix}_preview_{qid}"):
            st.session_state[f"{key_prefix}_show_prev_{qid}"] = True

    if q["topic"] == 8 and st.session_state.get(f"{key_prefix}_show_prev_{qid}"):
        code_to_preview = full_code_val
        if mode == "blanks":
            spliced, err = splice_blanks(q["template"], blanks_values)
            if err:
                st.warning(err)
                code_to_preview = ""
            else:
                code_to_preview = spliced
        if code_to_preview:
            render_live_streamlit_preview(code_to_preview, q)

    if result_state_key in st.session_state:
        render_grade_feedback(
            st.session_state[result_state_key],
            show_explanation=allow_hints,
            explanation=q.get("explanation", ""),
            ref_code=q.get("reference_code", ""),
        )
    if allow_hints:
        render_progressive_hints(q, key_prefix)

    return {"mode": mode, "blanks": blanks_values, "full_code": full_code_val}
