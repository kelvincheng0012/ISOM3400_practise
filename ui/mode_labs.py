"""Mode 1: Hands-On Practical Labs (Extra-Deep Topic 6 BS4, Topic 7 Pandas, Topic 8 Streamlit + T1-T5)."""
from __future__ import annotations

from typing import Any

from bs4 import BeautifulSoup
import pandas as pd
import streamlit as st

from content.evaluators import eval_s3_penguins_dashboard
from content.labs import PYTHON_T1_T5_LABS, T6_LABS, T7_LABS
from data.datasets import DATASET_CATALOG, load_penguins, load_retail_orders, load_stocks
from data.html_fixtures import HTML_FIXTURE_CATALOG
from engine.persistence import mark_lab_status
from engine.sandbox import MockResponse, execute_code
from ui.helpers import LiveStProxy


def _render_lab_cases(cases: list[dict[str, Any]]) -> bool:
    all_ok = len(cases) > 0 and all(c["passed"] for c in cases)
    if all_ok:
        st.success(f"All {len(cases)} checks passed!")
    else:
        st.warning(f"Passed {sum(1 for c in cases if c['passed'])}/{len(cases)} checks.")
    for c in cases:
        icon = "✅" if c["passed"] else "❌"
        line = f"{icon} **{c['name']}**"
        if not c["passed"]:
            line += f" — Expected `{c['expected']}`, got `{c['actual']}`"
        st.markdown(line)
    return all_ok


def _render_t6_studio(progress: dict[str, Any]) -> None:
    st.subheader("Topic 6: BeautifulSoup Live Inspector & Scraping Studio")
    fix_keys = list(HTML_FIXTURE_CATALOG.keys())
    chosen_key = st.selectbox(
        "Choose an offline HTML page to inspect & scrape:",
        options=fix_keys,
        format_func=lambda k: HTML_FIXTURE_CATALOG[k][0],
        key="lab_t6_fixture",
    )
    _, html_str = HTML_FIXTURE_CATALOG[chosen_key]

    col_html, col_test = st.columns([1.15, 1])
    with col_html:
        tab_src, tab_ren = st.tabs(["HTML Source", "Rendered Page"])
        with tab_src:
            st.code(html_str, language="html")
        with tab_ren:
            st.components.v1.html(html_str, height=300, scrolling=True)

    with col_test:
        st.markdown("**Quick Selector & `.find_all()` Tester**")
        method = st.radio("Method", [".select(css)", ".find_all(tag, class_)"], horizontal=True, key="lab_t6_method")
        soup = BeautifulSoup(html_str, "html.parser")
        if method == ".select(css)":
            css_q = st.text_input("CSS selector", value="div.product-card" if chosen_key == "ecommerce" else ("div.review_table_row" if chosen_key == "critic_reviews" else "div"), key="lab_t6_css")
            try:
                matches = soup.select(css_q) if css_q.strip() else []
                st.caption(f"Matched **{len(matches)}** element(s)")
                for i, tag in enumerate(matches[:5]):
                    with st.expander(f"Match #{i + 1}: <{tag.name}>", expanded=(i == 0)):
                        st.code(tag.prettify()[:800], language="html")
                        st.write("`.get_text('; ', strip=True)`:", tag.get_text("; ", strip=True)[:220])
            except Exception as exc:
                st.error(f"Selector error: {exc}")
        else:
            c1, c2 = st.columns(2)
            tag_name = c1.text_input("Tag name", value="div", key="lab_t6_tag")
            cls_name = c2.text_input("class_ filter (optional)", value="", key="lab_t6_cls")
            kwargs = {"class_": cls_name.strip()} if cls_name.strip() else {}
            matches = soup.find_all(tag_name.strip() or None, **kwargs)
            st.caption(f"Matched **{len(matches)}** element(s)")
            for i, tag in enumerate(matches[:5]):
                with st.expander(f"Match #{i + 1}: <{tag.name}>", expanded=(i == 0)):
                    st.code(tag.prettify()[:800], language="html")
                    st.write("`.get_text(strip=True)`:", tag.get_text(strip=True)[:220])

    st.divider()
    st.markdown("**Freeform BeautifulSoup Sandbox** (`response`, `soup`, `BeautifulSoup`, `pd` preloaded)")
    sandbox_code = st.text_area(
        "Write & run BeautifulSoup code on the selected HTML:",
        value=(
            "soup = BeautifulSoup(response.content, 'html.parser')\n"
            "links = [(a.get_text(strip=True), a.get('href')) for a in soup.find_all('a')]\n"
            "print(f'Found {len(links)} links:')\n"
            "result_df = pd.DataFrame(links, columns=['Text', 'Href'])\n"
        ),
        height=170,
        key="lab_t6_free_code",
    )
    if st.button("Run BS4 Sandbox", type="primary", key="lab_t6_free_run"):
        res = execute_code(sandbox_code, extra_globals={"response": MockResponse(html_str), "soup": BeautifulSoup(html_str, "html.parser")})
        if not res.success:
            st.error(res.error)
        else:
            if res.stdout:
                st.code(res.stdout, language="text")
            for k, v in res.namespace.items():
                if isinstance(v, pd.DataFrame):
                    st.markdown(f"**DataFrame `{k}`:**")
                    st.dataframe(v, width="stretch")

    st.divider()
    st.markdown("### Verified Topic 6 Scraping Challenges")
    for lab in T6_LABS:
        done = progress.get("lab_completions", {}).get(lab["id"], {}).get("completed", False)
        badge = " ✅ Completed" if done else ""
        with st.expander(f"{lab['title']}{badge}", expanded=not done):
            st.markdown(lab["instructions"])
            code_val = st.text_area("Code Editor", value=lab["starter"], height=200, key=f"code_{lab['id']}")
            c_run, _ = st.columns([1.2, 4])
            if c_run.button("Run & Verify", type="primary", key=f"btn_{lab['id']}"):
                cases = lab["verifier"](code_val)
                ok = _render_lab_cases(cases)
                mark_lab_status(progress, lab["id"], ok, code_val)
            with st.expander("Reference Solution"):
                st.code(lab["solution"], language="python")


def _render_t7_workbench(progress: dict[str, Any]) -> None:
    st.subheader("Topic 7: Pandas Data Workbench")
    ds_keys = list(DATASET_CATALOG.keys())
    ds_key = st.selectbox(
        "Select an offline course dataset:",
        options=ds_keys,
        format_func=lambda k: f"{DATASET_CATALOG[k][0]} — {DATASET_CATALOG[k][1]}",
        key="lab_t7_ds",
    )
    _, _, loader = DATASET_CATALOG[ds_key]
    df = loader()

    t_prev, t_info = st.tabs(["Data Preview", "Column Types & Summary (.dtypes / .describe)"])
    with t_prev:
        st.caption(f"Preloaded as `df` ({df.shape[0]} rows × {df.shape[1]} cols)")
        st.dataframe(df.head(20), width="stretch")
    with t_info:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Column dtypes & Non-Null Counts**")
            info_df = pd.DataFrame({"Column": df.columns, "Dtype": [str(t) for t in df.dtypes], "Nulls": df.isna().sum().values})
            st.dataframe(info_df, width="stretch")
        with c2:
            st.markdown("**Numeric Summary (.describe())**")
            st.dataframe(df.describe(), width="stretch")

    st.markdown("**Freeform Pandas Sandbox** (assign output to `result` or `print(...)`)")
    default_pd = (
        "# Try .loc, .iloc, .query(), .groupby(), .sort_values()\n"
        "result = df.head(5)\n"
        "print('Columns:', list(df.columns))\n"
    )
    if ds_key == "retail_orders":
        default_pd = (
            "df['net_rev'] = df['unit_price'] * df['quantity'] * (1 - df['discount_pct']/100)\n"
            "result = df.groupby('region', as_index=False)['net_rev'].sum().sort_values('net_rev', ascending=False)\n"
        )
    elif ds_key == "penguins":
        default_pd = (
            "result = df.query('bill_length_mm > 40').groupby('species', as_index=False).mean(numeric_only=True)\n"
        )
    code_pd = st.text_area("Pandas Code:", value=default_pd, height=160, key=f"lab_t7_free_{ds_key}")
    if st.button("Run Pandas Sandbox", type="primary", key="lab_t7_free_run"):
        res = execute_code(code_pd, extra_globals={"df": df.copy()})
        if not res.success:
            st.error(res.error)
        else:
            if res.stdout:
                st.code(res.stdout, language="text")
            if "result" in res.namespace:
                out = res.namespace["result"]
                if isinstance(out, (pd.DataFrame, pd.Series)):
                    st.dataframe(out, width="stretch")
                else:
                    st.write("`result` =", out)

    st.divider()
    st.markdown("### Verified Topic 7 Pandas Challenges")
    for lab in T7_LABS:
        done = progress.get("lab_completions", {}).get(lab["id"], {}).get("completed", False)
        badge = " ✅ Completed" if done else ""
        with st.expander(f"{lab['title']}{badge}", expanded=not done):
            st.markdown(lab["instructions"])
            code_val = st.text_area("Code Editor", value=lab["starter"], height=160, key=f"code_{lab['id']}")
            if st.button("Run & Verify", type="primary", key=f"btn_{lab['id']}"):
                cases = lab["verifier"](code_val)
                ok = _render_lab_cases(cases)
                mark_lab_status(progress, lab["id"], ok, code_val)
            with st.expander("Reference Solution"):
                st.code(lab["solution"], language="python")


def _render_t8_studio(progress: dict[str, Any]) -> None:
    st.subheader("Topic 8: Live Streamlit Widget, Chart & App Sandbox")
    tab_w, tab_c, tab_app = st.tabs([
        "1. Live Widget & Session State Inspector",
        "2. Chart Suitability Studio",
        "3. Live Streamlit App Builder",
    ])

    with tab_w:
        st.markdown("Interact with every widget listed in the **Final Exam Review Guide** and see the exact Python return value & type!")
        col_left, col_right = st.columns(2)
        with col_left:
            v_sb = st.selectbox("st.selectbox", ["All", "Adelie", "Gentoo", "Chinstrap"], key="demo_sb")
            v_rad = st.radio("st.radio", ["Daily", "Weekly", "Monthly"], horizontal=True, key="demo_rad")
            v_ms = st.multiselect("st.multiselect", ["AAPL", "AMZN", "IBM", "MSFT"], default=["AAPL", "AMZN"], key="demo_ms")
            v_sl = st.slider("st.slider (range tuple)", min_value=30, max_value=60, value=(35, 50), key="demo_sl")
            v_num = st.number_input("st.number_input", min_value=0, max_value=100, value=25, step=5, key="demo_num")
        with col_right:
            v_txt = st.text_input("st.text_input", value="ISOM 3400", key="demo_txt")
            v_area = st.text_area("st.text_area", value="Multi-line note", height=70, key="demo_area")
            v_chk = st.checkbox("st.checkbox", value=True, key="demo_chk")
            v_tog = st.toggle("st.toggle", value=False, key="demo_tog")
            v_btn = st.button("st.button (triggers True for 1 rerun only!)", key="demo_btn")

        if "demo_clicks" not in st.session_state:
            st.session_state.demo_clicks = 0
        if v_btn:
            st.session_state.demo_clicks += 1

        summary_rows = [
            ("st.selectbox", repr(v_sb), type(v_sb).__name__),
            ("st.radio", repr(v_rad), type(v_rad).__name__),
            ("st.multiselect", repr(v_ms), type(v_ms).__name__),
            ("st.slider (2-value)", repr(v_sl), type(v_sl).__name__),
            ("st.number_input", repr(v_num), type(v_num).__name__),
            ("st.text_input", repr(v_txt), type(v_txt).__name__),
            ("st.text_area", repr(v_area), type(v_area).__name__),
            ("st.checkbox", repr(v_chk), type(v_chk).__name__),
            ("st.toggle", repr(v_tog), type(v_tog).__name__),
            ("st.button", repr(v_btn), type(v_btn).__name__),
            ("st.session_state.demo_clicks", repr(st.session_state.demo_clicks), "int (persists!)"),
        ]
        st.dataframe(pd.DataFrame(summary_rows, columns=["Widget / State", "Current Return Value", "Python Type"]), width="stretch")

    with tab_c:
        st.markdown("**Choosing the Right Streamlit Chart (Exam Guide Topic 8)**")
        chart_type = st.radio(
            "Select chart type to inspect:",
            ["line_chart", "area_chart", "bar_chart", "scatter_chart"],
            horizontal=True,
            key="demo_chart_kind",
        )
        stocks = load_stocks()
        penguins = load_penguins().dropna()
        orders = load_retail_orders()
        orders["net_rev"] = orders["unit_price"] * orders["quantity"] * (1 - orders["discount_pct"] / 100)

        if chart_type == "line_chart":
            st.info("**Best suited for:** Continuous trends over time (e.g., stock prices across dates).")
            st.code("st.line_chart(stocks, x='date', y='price', color='symbol')", language="python")
            st.line_chart(stocks, x="date", y="price", color="symbol")
        elif chart_type == "area_chart":
            st.info("**Best suited for:** Cumulative volume or trends over time where filled magnitude matters.")
            st.code("st.area_chart(stocks.query(\"symbol in ['AAPL', 'MSFT']\"), x='date', y='price', color='symbol')", language="python")
            st.area_chart(stocks.query("symbol in ['AAPL', 'MSFT']"), x="date", y="price", color="symbol")
        elif chart_type == "bar_chart":
            st.info("**Best suited for:** Comparing discrete categories (e.g., revenue by region, bill length by species).")
            st.code("st.bar_chart(orders, x='region', y='net_rev', color='category')", language="python")
            st.bar_chart(orders, x="region", y="net_rev", color="category")
        else:
            st.info("**Best suited for:** Exploring relationships/correlation between two numeric variables.")
            st.code("st.scatter_chart(penguins, x='bill_length_mm', y='body_mass_g', color='species')", language="python")
            st.scatter_chart(penguins, x="bill_length_mm", y="body_mass_g", color="species")

    with tab_app:
        st.markdown("**Live Streamlit App Builder** (`st`, `pd`, `penguins_df`, `stocks` preloaded)")
        app_code = st.text_area(
            "Write live Streamlit code (rendered below in real time!):",
            value=(
                "species = st.selectbox('Select Species', ['All', 'Adelie', 'Gentoo', 'Chinstrap'], key='live_sp')\n"
                "bill_range = st.slider('Select Bill Length Range (mm)', min_value=30, max_value=60, value=(30, 60), key='live_sl')\n"
                "filtered_df = penguins_df.copy()\n"
                "if species != 'All':\n"
                "    filtered_df = filtered_df.query(f\"species == '{species}'\")\n"
                "filtered_df = filtered_df.query(f\"bill_length_mm >= {bill_range[0]} and bill_length_mm <= {bill_range[1]}\")\n"
                "st.markdown(f'**Matching rows:** {len(filtered_df)}')\n"
                "st.bar_chart(filtered_df, x='species', y='bill_length_mm')\n"
            ),
            height=220,
            key="lab_t8_live_code",
        )
        c1, _ = st.columns([1.4, 2])
        if c1.button("Verify Against Exam Sample Q2 Spec", type="primary", key="lab_t8_verify"):
            eval_out = eval_s3_penguins_dashboard(app_code)
            ok = _render_lab_cases(eval_out["cases"])
            mark_lab_status(progress, "LAB_T8_PENGUINS", ok, app_code)

        with st.container(border=True):
            st.caption("Live Rendered Streamlit Output")
            res = execute_code(app_code, extra_globals={"st": LiveStProxy(st, prefix="t8_lab"), "penguins_df": load_penguins(), "stocks": load_stocks()})
            if not res.success:
                st.error(res.error)


def _render_t1_5_labs(progress: dict[str, Any]) -> None:
    st.subheader("Topics 1–5: Practical Python Business Coding Labs")
    for lab in PYTHON_T1_T5_LABS:
        done = progress.get("lab_completions", {}).get(lab["id"], {}).get("completed", False)
        badge = " ✅ Completed" if done else ""
        with st.expander(f"{lab['title']}{badge}", expanded=not done):
            st.markdown(lab["instructions"])
            code_val = st.text_area("Code Editor", value=lab["starter"], height=180, key=f"code_{lab['id']}")
            if st.button("Run & Verify", type="primary", key=f"btn_{lab['id']}"):
                cases = lab["verifier"](code_val)
                ok = _render_lab_cases(cases)
                mark_lab_status(progress, lab["id"], ok, code_val)
            with st.expander("Reference Solution"):
                st.code(lab["solution"], language="python")

    st.divider()
    st.markdown("**Freeform Python Playground**")
    py_code = st.text_area("Run any Python snippet:", value="data = [('A', 3), ('B', 1), ('C', 2)]\nprint(sorted(data, key=lambda x: -x[1]))", height=120, key="lab_t15_free")
    if st.button("Run Python", key="lab_t15_run"):
        res = execute_code(py_code)
        if not res.success:
            st.error(res.error)
        elif res.stdout:
            st.code(res.stdout, language="text")
        else:
            st.info("Executed cleanly (no stdout).")


def render_labs_mode(progress: dict[str, Any]) -> None:
    st.header("Hands-On Practical Labs")
    st.caption("100% offline coding sandboxes with real BeautifulSoup, Pandas, Streamlit, and Python execution.")
    tabs = st.tabs([
        "Topic 6: BeautifulSoup Studio",
        "Topic 7: Pandas Workbench",
        "Topic 8: Streamlit Live Studio",
        "Topics 1–5: Python Core Labs",
    ])
    with tabs[0]:
        _render_t6_studio(progress)
    with tabs[1]:
        _render_t7_workbench(progress)
    with tabs[2]:
        _render_t8_studio(progress)
    with tabs[3]:
        _render_t1_5_labs(progress)
