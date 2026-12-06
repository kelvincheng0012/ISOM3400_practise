"""Comprehensive unittest suite for ISOM 3400 Practical Exam Studio."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

PLATFORM_DIR = Path(__file__).resolve().parent.parent
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

from content.coding_bank import SECTION2_QUESTIONS, SECTION3_QUESTIONS
from content.labs import PYTHON_T1_T5_LABS, T6_LABS, T7_LABS
from content.mcq_bank import MCQ_QUESTIONS
from content.mock_exams import build_mock_exam
from content.question_bank import ALL_QUESTIONS, QUESTIONS_BY_ID, filter_questions
from content.topics import SOURCES, TOPICS
from data.datasets import DATASET_CATALOG
from data.html_fixtures import HTML_FIXTURE_CATALOG
from engine.grading import grade_code_question, grade_mcq
from engine.persistence import (
    load_progress,
    mark_lab_status,
    record_question_attempt,
    save_mock_exam_report,
    toggle_mistake_mastered,
)
from engine.sandbox import MockSt, execute_code, splice_blanks


class TestOfflineFixtures(unittest.TestCase):
    def test_datasets_load_offline(self):
        for key, (fname, _, loader) in DATASET_CATALOG.items():
            df = loader()
            self.assertGreater(len(df), 0, f"Dataset {key} ({fname}) is empty")

    def test_html_fixtures_non_empty(self):
        for key, (_, html) in HTML_FIXTURE_CATALOG.items():
            self.assertIn("<html", html.lower(), f"HTML fixture {key} missing <html>")


class TestMCQBank(unittest.TestCase):
    def test_mcq_coverage_and_schema(self):
        self.assertGreaterEqual(len(MCQ_QUESTIONS), 40)
        topic_counts = {t: 0 for t in range(1, 9)}
        for q in MCQ_QUESTIONS:
            self.assertEqual(len(q["options"]), 4, q["id"])
            self.assertIn(q["correct_index"], range(4), q["id"])
            self.assertEqual(len(q["hints"]), 3, q["id"])
            self.assertEqual(q["points"], 2, q["id"])
            topic_counts[q["topic"]] += 1
        for t, cnt in topic_counts.items():
            self.assertGreaterEqual(cnt, 5, f"Topic {t} has <5 MCQs")

    def test_grade_mcq_cases(self):
        q = MCQ_QUESTIONS[0]
        ok = grade_mcq(q, q["correct_index"])
        self.assertTrue(ok.passed)
        self.assertEqual(ok.score, 2.0)

        wrong_idx = (q["correct_index"] + 1) % 4
        bad = grade_mcq(q, wrong_idx)
        self.assertFalse(bad.passed)
        self.assertEqual(bad.score, 0.0)

        none_res = grade_mcq(q, None)
        self.assertFalse(none_res.passed)
        self.assertEqual(none_res.score, 0.0)


class TestHybridCodingGrading(unittest.TestCase):
    def test_all_section2_reference_and_alt_blanks(self):
        for q_raw in SECTION2_QUESTIONS:
            q = QUESTIONS_BY_ID[q_raw["id"]]
            res = grade_code_question(q, mode="blanks", blanks=q["sample_blanks"])
            self.assertTrue(res.passed, f"{q['id']} sample_blanks failed: {res.error} | {res.case_details}")
            self.assertEqual(res.score, float(q["points"]), q["id"])

            if "alt_blanks" in q:
                alt_res = grade_code_question(q, mode="blanks", blanks=q["alt_blanks"])
                self.assertTrue(alt_res.passed, f"{q['id']} alt_blanks failed: {alt_res.error} | {alt_res.case_details}")

            ref_res = grade_code_question(q, mode="scratch", full_code=q["reference_code"])
            self.assertTrue(ref_res.passed, f"{q['id']} reference_code failed: {ref_res.error} | {ref_res.case_details}")

    def test_all_section3_blanks_and_from_scratch(self):
        for q_raw in SECTION3_QUESTIONS:
            q = QUESTIONS_BY_ID[q_raw["id"]]
            res = grade_code_question(q, mode="blanks", blanks=q["sample_blanks"])
            self.assertTrue(res.passed, f"{q['id']} sample_blanks failed: {res.error} | {res.case_details}")
            self.assertEqual(res.score, 10.0, q["id"])

            if "alt_blanks" in q:
                alt_res = grade_code_question(q, mode="blanks", blanks=q["alt_blanks"])
                self.assertTrue(alt_res.passed, f"{q['id']} alt_blanks failed: {alt_res.error} | {alt_res.case_details}")

            scratch_res = grade_code_question(q, mode="scratch", full_code=q["reference_code"])
            self.assertTrue(scratch_res.passed, f"{q['id']} scratch failed: {scratch_res.error} | {scratch_res.case_details}")
            self.assertEqual(scratch_res.score, 10.0, q["id"])

    def test_rejects_hardcoding_and_wrong_selectors(self):
        # Hardcoded profit should fail dynamic test case
        q_profit = QUESTIONS_BY_ID["S2_T2_01"]
        res = grade_code_question(q_profit, mode="blanks", blanks={"1": "20000, 35000, 50000, 60000"})
        # Actually [20000, 35000, 50000, 60000] is a list literal inside [...] -> [[...]] so fails both!
        self.assertFalse(res.passed)

        # Wrong <a> selector in Critic Reviews grabs critic profile link instead of Full Review link
        q_critic = QUESTIONS_BY_ID["S3_CRITIC_REVIEWS"]
        bad_blanks = dict(q_critic["sample_blanks"])
        bad_blanks["5"] = "'a'"
        bad_res = grade_code_question(q_critic, mode="blanks", blanks=bad_blanks)
        self.assertFalse(bad_res.passed)
        self.assertLess(bad_res.score, 10.0)


class TestSandboxAndSplicer(unittest.TestCase):
    def test_splice_edge_cases(self):
        # Empty blank
        _, err = splice_blanks("x = ___1___", {"1": "   "})
        self.assertIsNotNone(err)

        # Multiline blank rejected
        _, err2 = splice_blanks("x = ___1___", {"1": "1\n2"})
        self.assertIsNotNone(err2)

        # Dot-bracket graceful splicing: .___1___ with ['href']
        spliced, err3 = splice_blanks("link = tag.___1___", {"1": "['href']"})
        self.assertIsNone(err3)
        self.assertEqual(spliced, "link = tag['href']")

    def test_sandbox_security_and_timeout(self):
        bad_imp = execute_code("import os\nprint(os.getcwd())")
        self.assertFalse(bad_imp.success)
        self.assertIn("SecurityError", bad_imp.error or "")

        bad_open = execute_code("open('x.txt', 'w')")
        self.assertFalse(bad_open.success)
        self.assertIn("SecurityError", bad_open.error or "")

        loop_res = execute_code("while True:\n    pass", timeout_sec=0.4)
        self.assertFalse(loop_res.success)
        self.assertIn("TimeoutError", loop_res.error or "")

    def test_mock_st_containers_and_session_state(self):
        st_mock = MockSt(widget_overrides={"text_input": "hello", "button": True})
        code = (
            "if 'hits' not in st.session_state:\n"
            "    st.session_state.hits = 0\n"
            "c1, c2 = st.columns([2, 1])\n"
            "msg = c1.text_input('Input', key='msg')\n"
            "if c2.button('Go'):\n"
            "    st.session_state.hits += 1\n"
        )
        res = execute_code(code, extra_globals={"st": st_mock})
        self.assertTrue(res.success, res.error)
        self.assertEqual(st_mock.session_state.hits, 1)
        self.assertEqual(st_mock.session_state["msg"], "hello")


class TestLabsAndMockExams(unittest.TestCase):
    def test_all_labs_pass_on_solutions(self):
        for lab in T6_LABS + T7_LABS + PYTHON_T1_T5_LABS:
            cases = lab["verifier"](lab["solution"])
            self.assertTrue(len(cases) > 0 and all(c["passed"] for c in cases), f"{lab['id']} failed: {cases}")

            empty_cases = lab["verifier"](lab["starter"])
            self.assertFalse(all(c["passed"] for c in empty_cases), f"{lab['id']} starter unexpectedly passed")

    def test_mock_exam_structure_40_30_30(self):
        paper_a = build_mock_exam("Paper A (Official-Aligned)")
        paper_b = build_mock_exam("Paper B (Business Scenarios)")
        paper_r = build_mock_exam("Balanced Random Exam", seed=42)

        for paper in (paper_a, paper_b, paper_r):
            self.assertEqual(len(paper["section1"]), 20)
            self.assertEqual(len(paper["section2"]), 6)
            self.assertEqual(len(paper["section3"]), 3)
            self.assertEqual(paper["max_points"][1], 40)
            self.assertEqual(paper["max_points"][2], 30)
            self.assertEqual(paper["max_points"][3], 30)
            self.assertEqual(paper["max_points"]["total"], 100)
            all_ids = [q["id"] for q in paper["section1"] + paper["section2"] + paper["section3"]]
            self.assertEqual(len(all_ids), len(set(all_ids)), "Duplicate question IDs in mock exam")

        # Verify Paper A and Paper B have disjoint S2 and S3 sets
        a_s23 = {q["id"] for q in paper_a["section2"] + paper_a["section3"]}
        b_s23 = {q["id"] for q in paper_b["section2"] + paper_b["section3"]}
        self.assertTrue(a_s23.isdisjoint(b_s23))

    def test_topic8_import_streamlit_and_unfiltered_chart_rejected(self):
        # Student From-Scratch solution that explicitly writes `import streamlit as st`
        q_pen = QUESTIONS_BY_ID["S3_PENGUINS_APP"]
        code_with_import = "import streamlit as st\nimport pandas as pd\n" + q_pen["reference_code"]
        res = grade_code_question(q_pen, mode="scratch", full_code=code_with_import)
        self.assertTrue(res.passed, f"import streamlit as st broke grading: {res.error} | {res.case_details}")

        # Passing unfiltered penguins_df to st.bar_chart must fail chart check
        bad_code = q_pen["reference_code"].replace(
            "st.bar_chart(filtered_df, x='species', y='bill_length_mm')",
            "st.bar_chart(penguins_df, x='species', y='bill_length_mm')",
        )
        bad_res = grade_code_question(q_pen, mode="scratch", full_code=bad_code)
        self.assertFalse(bad_res.passed)

    def test_lab_verifier_handles_exceptions_and_timeout(self):
        # Exception inside student function should return failed case, not crash
        lab_t3 = next(l for l in PYTHON_T1_T5_LABS if l["id"] == "LAB_T3_LOOKUP")
        cases = lab_t3["verifier"]("def get_first_score(scores, name):\n    return scores[name][0]\n")
        self.assertTrue(len(cases) == 3 and not all(c["passed"] for c in cases))

        # Infinite loop inside student function should time out cleanly
        lab_t1 = next(l for l in PYTHON_T1_T5_LABS if l["id"] == "LAB_T1_RECEIPT")
        t_cases = lab_t1["verifier"]("def format_receipt(item, qty, price, discount):\n    while True:\n        pass\n")
        self.assertTrue(len(t_cases) >= 1 and not t_cases[0]["passed"])

    def test_question_filters(self):
        self.assertEqual(len(filter_questions()), len(ALL_QUESTIONS))
        t6_s3 = filter_questions(topics=[6], sections=[3])
        self.assertGreaterEqual(len(t6_s3), 2)

    def test_all_questions_metadata_consistent(self):
        self.assertEqual(len(ALL_QUESTIONS), len(QUESTIONS_BY_ID))
        for q in ALL_QUESTIONS:
            self.assertIn(q["topic"], TOPICS, q["id"])
            self.assertIn(q["source"], SOURCES, q["id"])
            self.assertEqual(len(q.get("hints", [])), 3, q["id"])


class TestStreamlitUIEndToEnd(unittest.TestCase):
    def test_all_modes_live_preview_and_mock_exam_flow(self):
        from streamlit.testing.v1 import AppTest
        import engine.persistence as persistence

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_progress = Path(tmpdir) / "user_progress.json"
            with patch.object(persistence, "DEFAULT_STATE_PATH", tmp_progress):
                at = AppTest.from_file(str(PLATFORM_DIR / "app.py"), default_timeout=15)
                at.run()
                self.assertEqual(len(at.exception), 0, f"Mode 1 raised: {at.exception}")
                # Live Streamlit App Builder widgets inside ThreadPoolExecutor MUST render!
                sb_keys = [s.key for s in at.selectbox]
                sl_keys = [s.key for s in at.slider]
                self.assertIn("live_sp", sb_keys, f"Live preview selectbox missing: {sb_keys}")
                self.assertIn("live_sl", sl_keys, f"Live preview slider missing: {sl_keys}")

                # Mode 2: Drills — answer MCQ_T1_01 incorrectly, verify Mistake Bank updates
                at.sidebar.radio[0].set_value("2. Exam-Format Drills").run()
                self.assertEqual(len(at.exception), 0, f"Mode 2 raised: {at.exception}")
                at.radio(key="drill_mcq_MCQ_T1_01").set_value(1).run()
                at.button(key="drill_chk_MCQ_T1_01").click().run()
                self.assertEqual(len(at.exception), 0)
                self.assertTrue(len(at.error) >= 1)

                # Mode 3: Start Timed Mock Exam, answer 1st MCQ, submit
                at.sidebar.radio[0].set_value("3. Timed Full Mock Exam").run()
                self.assertEqual(len(at.exception), 0, f"Mode 3 raised: {at.exception}")
                at.button(key="mock_start_btn").click().run()
                self.assertEqual(len(at.exception), 0, f"Mock start raised: {at.exception}")
                at.button(key="mock_submit_btn").click().run()
                self.assertEqual(len(at.exception), 0, f"Mock submit raised: {at.exception}")
                self.assertTrue(any("Mock Exam Submitted" in s.value for s in at.success))

                # Mode 4: Mistake Bank should now show recorded mistakes without errors
                at.sidebar.radio[0].set_value("4. Mistake & Weak-Topic Review").run()
                self.assertEqual(len(at.exception), 0, f"Mode 4 raised: {at.exception}")
                self.assertIn("mistake_retry_select", [s.key for s in at.selectbox])


class TestPersistence(unittest.TestCase):
    def test_json_roundtrip_and_mistake_bank(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            p = Path(tmpdir) / "progress.json"
            state = load_progress(p)
            record_question_attempt(state, "MCQ_T1_01", passed=False, score=0.0, max_score=2.0, last_answer=1, path=p)
            reloaded = load_progress(p)
            self.assertIn("MCQ_T1_01", reloaded["mistake_bank"])
            self.assertFalse(reloaded["mistake_bank"]["MCQ_T1_01"]["mastered"])

            # Solving it marks mastered automatically
            record_question_attempt(reloaded, "MCQ_T1_01", passed=True, score=2.0, max_score=2.0, last_answer=0, path=p)
            reloaded2 = load_progress(p)
            self.assertTrue(reloaded2["mistake_bank"]["MCQ_T1_01"]["mastered"])

            toggle_mistake_mastered(reloaded2, "MCQ_T1_01", False, path=p)
            self.assertFalse(load_progress(p)["mistake_bank"]["MCQ_T1_01"]["mastered"])

            mark_lab_status(reloaded2, "LAB_T6_COUNTRIES", True, "code", path=p)
            self.assertTrue(load_progress(p)["lab_completions"]["LAB_T6_COUNTRIES"]["completed"])

            save_mock_exam_report(reloaded2, {"exam_id": "M1", "total_score": 88.0}, path=p)
            self.assertEqual(len(load_progress(p)["mock_exams"]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
