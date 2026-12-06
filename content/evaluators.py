"""Functional test evaluators for Section 2 and Section 3 coding problems."""
from __future__ import annotations

from typing import Any
import pandas as pd

from data.datasets import load_medals, load_penguins, load_retail_orders, load_stocks, load_university_students
from data.html_fixtures import CRITIC_REVIEWS_HTML, ECOMMERCE_CATALOG_HTML, ISOM_EXAMS_HTML
from engine.sandbox import MockResponse, MockSt, call_with_timeout, execute_code


def _make_case(name: str, passed: bool, expected: Any = None, actual: Any = None, detail: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "expected": "" if expected is None else repr(expected)[:220],
        "actual": "" if actual is None else repr(actual)[:220],
        "detail": detail,
    }


def eval_s2_profit_zip(code: str) -> dict[str, Any]:
    cases = []
    # Case 1: Run code as-is (default revenue & cost)
    res1 = execute_code(code)
    if not res1.success:
        return {"cases": [_make_case("Default dataset", False, detail=res1.error)], "fatal_error": res1.error, "stdout": res1.stdout}
    actual1 = res1.namespace.get("profit")
    exp1 = [20000, 35000, 50000, 60000]
    cases.append(_make_case("Default revenue & cost", actual1 == exp1, exp1, actual1))

    # Case 2: Swap in dynamic values after initialization by modifying the expression?
    # Rewrite initial revenue/cost assignments if user kept template, or test expression dynamically:
    lines = code.splitlines()
    if any("revenue =" in ln for ln in lines) and any("cost =" in ln for ln in lines):
        # Replace first two assignments with different numbers (same length 4 + diff length 3 check)
        patched = code.replace("[30000, 50000, 70000, 90000]", "[12000, 45000, 80000, 15000]").replace(
            "[10000, 15000, 20000, 30000]", "[5000, 20000, 25000, 18000]"
        )
        res2 = execute_code(patched)
        exp2 = [7000, 25000, 55000, -3000]
        actual2 = res2.namespace.get("profit") if res2.success else res2.error
        cases.append(_make_case("Dynamic values (prevents hardcoding)", res2.success and actual2 == exp2, exp2, actual2))
    return {"cases": cases, "stdout": res1.stdout}


def eval_s2_swap_dict(code: str) -> dict[str, Any]:
    res = execute_code(code)
    if not res.success:
        return {"cases": [_make_case("Compile & define function", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    fn = res.namespace.get("swap_keys_values")
    if not callable(fn):
        err = "Function `swap_keys_values` was not defined."
        return {"cases": [_make_case("Function definition", False, detail=err)], "fatal_error": err, "stdout": res.stdout}
    tests = [
        ("Sample {'a': 1, 'b': 2, 'c': 7}", {"a": 1, "b": 2, "c": 7}, {1: "a", 2: "b", 7: "c"}),
        ("Strings {'USD': 'Dollar', 'HKD': 'HK Dollar'}", {"USD": "Dollar", "HKD": "HK Dollar"}, {"Dollar": "USD", "HK Dollar": "HKD"}),
        ("Empty dict {}", {}, {}),
    ]
    cases = []
    for label, inp, exp in tests:
        try:
            out = call_with_timeout(fn, dict(inp))
            cases.append(_make_case(label, out == exp, exp, out))
        except Exception as exc:
            cases.append(_make_case(label, False, exp, f"Raised {type(exc).__name__}: {exc}"))
    return {"cases": cases, "stdout": res.stdout}


def eval_s2_safe_divide(code: str) -> dict[str, Any]:
    res = execute_code(code)
    if not res.success:
        return {"cases": [_make_case("Compile & define function", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    fn = res.namespace.get("safe_divide")
    if not callable(fn):
        return {"cases": [_make_case("Function definition", False, detail="Function `safe_divide` not found.")]}
    cases = []
    # Valid division
    import contextlib, io
    for label, a, b, exp_ret, exp_sub in [
        ("Valid 10 / 2", 10, 2, 5.0, ["Division successful", "Operation complete"]),
        ("ZeroDivisionError 10 / 0", 10, 0, "Cannot divide by zero", ["Operation complete"]),
        ("TypeError 10 / 'a'", 10, "a", "Invalid input type", ["Operation complete"]),
    ]:
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                ret = call_with_timeout(fn, a, b)
            printed = buf.getvalue()
            ok = (ret == exp_ret) and all(s.lower() in printed.lower() for s in exp_sub)
            cases.append(_make_case(label, ok, f"return={exp_ret!r}, stdout includes {exp_sub}", f"return={ret!r}, stdout={printed.strip()!r}"))
        except Exception as exc:
            cases.append(_make_case(label, False, exp_ret, f"Raised {type(exc).__name__}: {exc}"))
    return {"cases": cases, "stdout": res.stdout}


def eval_s2_build_menu(code: str) -> dict[str, Any]:
    res = execute_code(code)
    if not res.success:
        return {"cases": [_make_case("Define build_menu", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    fn = res.namespace.get("build_menu")
    if not callable(fn):
        return {"cases": [_make_case("Function definition", False, detail="Function `build_menu` not found.")]}
    tests = [
        ("3 items", ["pen", "notebook", "eraser"], {"Item 1": "pen", "Item 2": "notebook", "Item 3": "eraser"}),
        ("2 items", ["coffee", "tea"], {"Item 1": "coffee", "Item 2": "tea"}),
        ("Empty list", [], {}),
    ]
    cases = []
    for label, inp, exp in tests:
        try:
            out = fn(list(inp))
            cases.append(_make_case(label, out == exp, exp, out))
        except Exception as exc:
            cases.append(_make_case(label, False, exp, f"Raised {type(exc).__name__}: {exc}"))
    return {"cases": cases, "stdout": res.stdout}


def eval_s2_fstring_invoice(code: str) -> dict[str, Any]:
    res = execute_code(code)
    if not res.success:
        return {"cases": [_make_case("Run snippet", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    fn = res.namespace.get("format_line")
    if not callable(fn):
        return {"cases": [_make_case("Define format_line", False, detail="Function `format_line` not found.")]}
    tests = [
        ("Laptop line", ("Laptop", 2, 4500.5), "Laptop | Qty: 2 | Total: $9001.00"),
        ("Mouse line", ("Mouse", 3, 199.9), "Mouse | Qty: 3 | Total: $599.70"),
    ]
    cases = []
    for label, args, exp in tests:
        try:
            out = fn(*args)
            cases.append(_make_case(label, out == exp, exp, out))
        except Exception as exc:
            cases.append(_make_case(label, False, exp, f"Raised {type(exc).__name__}: {exc}"))
    return {"cases": cases, "stdout": res.stdout}


def eval_s2_string_slicing(code: str) -> dict[str, Any]:
    res = execute_code(code)
    if not res.success:
        return {"cases": [_make_case("Run snippet", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    fn = res.namespace.get("parse_sku")
    if not callable(fn):
        return {"cases": [_make_case("Define parse_sku", False, detail="Function `parse_sku` not found.")]}
    tests = [
        ("HK-ELEC-2026", "HK-ELEC-2026", ("HK", "ELEC", 2026)),
        ("SG-HOME-2025", "SG-HOME-2025", ("SG", "HOME", 2025)),
    ]
    cases = []
    for label, inp, exp in tests:
        try:
            out = fn(inp)
            cases.append(_make_case(label, out == exp, exp, out))
        except Exception as exc:
            cases.append(_make_case(label, False, exp, f"Raised {type(exc).__name__}: {exc}"))
    return {"cases": cases, "stdout": res.stdout}


def eval_s2_word_freq(code: str) -> dict[str, Any]:
    res = execute_code(code)
    if not res.success:
        return {"cases": [_make_case("Run snippet", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    fn = res.namespace.get("count_words")
    if not callable(fn):
        return {"cases": [_make_case("Define count_words", False, detail="Function `count_words` not found.")]}
    tests = [
        ("Mixed case", "Data science is data driven", {"data": 2, "science": 1, "is": 1, "driven": 1}),
        ("Single word", "Python python PYTHON", {"python": 3}),
    ]
    cases = []
    for label, inp, exp in tests:
        try:
            out = fn(inp)
            cases.append(_make_case(label, out == exp, exp, out))
        except Exception as exc:
            cases.append(_make_case(label, False, exp, f"Raised {type(exc).__name__}: {exc}"))
    return {"cases": cases, "stdout": res.stdout}


def eval_s2_lambda_sort(code: str) -> dict[str, Any]:
    res = execute_code(code)
    if not res.success:
        return {"cases": [_make_case("Run snippet", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    fn = res.namespace.get("rank_products")
    if not callable(fn):
        return {"cases": [_make_case("Define rank_products", False, detail="Function `rank_products` not found.")]}
    data1 = [("Keyboard", 120), ("Mouse", 250), ("Cable", 250), ("Monitor", 80)]
    exp1 = [("Cable", 250), ("Mouse", 250), ("Keyboard", 120), ("Monitor", 80)]
    data2 = [("Zeta", 10), ("Alpha", 10), ("Beta", 20)]
    exp2 = [("Beta", 20), ("Alpha", 10), ("Zeta", 10)]
    cases = []
    for label, inp, exp in [("Tie-breaker check", data1, exp1), ("Alphabetical tie check", data2, exp2)]:
        try:
            out = fn(list(inp))
            cases.append(_make_case(label, out == exp, exp, out))
        except Exception as exc:
            cases.append(_make_case(label, False, exp, f"Raised {type(exc).__name__}: {exc}"))
    return {"cases": cases, "stdout": res.stdout}


def eval_s2_kwargs_discount(code: str) -> dict[str, Any]:
    res = execute_code(code)
    if not res.success:
        return {"cases": [_make_case("Run snippet", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    fn = res.namespace.get("checkout_total")
    if not callable(fn):
        return {"cases": [_make_case("Define checkout_total", False, detail="Function `checkout_total` not found.")]}
    cases = []
    try:
        out1 = fn(100, 200, 50, discount=0.1)
        cases.append(_make_case("10% discount on [100,200,50]", round(out1, 2) == 315.0, 315.0, out1))
    except Exception as exc:
        cases.append(_make_case("10% discount", False, 315.0, str(exc)))
    try:
        out2 = fn(80, 20)
        cases.append(_make_case("Default discount=0.0", round(out2, 2) == 100.0, 100.0, out2))
    except Exception as exc:
        cases.append(_make_case("Default discount=0.0", False, 100.0, str(exc)))
    return {"cases": cases, "stdout": res.stdout}


def eval_s2_inventory_class(code: str) -> dict[str, Any]:
    res = execute_code(code)
    if not res.success:
        return {"cases": [_make_case("Define Product class", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    cls = res.namespace.get("Product")
    if cls is None:
        return {"cases": [_make_case("Class Product", False, detail="Class `Product` not found.")]}
    cases = []
    try:
        p = cls("Webcam", 450, 10)
        cases.append(_make_case("Init attributes", (p.name, p.price, p.stock) == ("Webcam", 450, 10), ("Webcam", 450, 10), (p.name, p.price, p.stock)))
        ok_sell = p.sell(4)
        cases.append(_make_case("sell(4) reduces stock to 6 & returns True", ok_sell is True and p.stock == 6, (True, 6), (ok_sell, p.stock)))
        fail_sell = p.sell(10)
        cases.append(_make_case("sell(10) fails when stock=6 & returns False", fail_sell is False and p.stock == 6, (False, 6), (fail_sell, p.stock)))
    except Exception as exc:
        cases.append(_make_case("Product lifecycle", False, detail=f"Raised {type(exc).__name__}: {exc}"))
    return {"cases": cases, "stdout": res.stdout}


def eval_s2_bank_account_class(code: str) -> dict[str, Any]:
    res = execute_code(code)
    if not res.success:
        return {"cases": [_make_case("Define BankAccount", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    cls = res.namespace.get("BankAccount")
    if cls is None:
        return {"cases": [_make_case("Class BankAccount", False, detail="Class `BankAccount` not found.")]}
    cases = []
    try:
        a = cls("Alice", 1000)
        b = cls("Bob")
        cases.append(_make_case("Default balance=0", b.balance == 0, 0, b.balance))
        a.deposit(500)
        b.deposit(200)
        cases.append(_make_case("Class attr bank_name & independent balances", a.bank_name == "HKUST Bank" and a.balance == 1500 and b.balance == 200, (1500, 200), (a.balance, b.balance)))
    except Exception as exc:
        cases.append(_make_case("BankAccount check", False, detail=f"Raised {type(exc).__name__}: {exc}"))
    return {"cases": cases, "stdout": res.stdout}


def eval_s2_bs4_catalog(code: str) -> dict[str, Any]:
    res = execute_code(code, extra_globals={"response": MockResponse(ECOMMERCE_CATALOG_HTML)})
    if not res.success:
        return {"cases": [_make_case("Run BS4 code", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    titles = res.namespace.get("titles")
    prices = res.namespace.get("prices")
    exp_titles = ['MacBook Air 13" M3', 'Logitech MX Master 3S', 'Dell UltraSharp 27 4K', 'ThinkPad X1 Carbon Gen 12', 'Keychron K2 Pro Mechanical Keyboard']
    exp_prices = [8999, 799, 4590, 12490, 698]
    return {
        "cases": [
            _make_case("Extracted 5 product titles", titles == exp_titles, exp_titles, titles),
            _make_case("Extracted 5 integer prices", prices == exp_prices, exp_prices, prices),
        ],
        "stdout": res.stdout,
    }


def eval_s2_bs4_select_links(code: str) -> dict[str, Any]:
    res = execute_code(code, extra_globals={"response": MockResponse(ECOMMERCE_CATALOG_HTML)})
    if not res.success:
        return {"cases": [_make_case("Run BS4 code", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    skus = res.namespace.get("skus")
    urls = res.namespace.get("urls")
    exp_skus = ["SKU-101", "SKU-102", "SKU-103", "SKU-104", "SKU-105"]
    exp_urls = [
        "/products/macbook-air-m3",
        "/products/mx-master-3s",
        "/products/dell-u2723qe",
        "/products/thinkpad-x1",
        "/products/keychron-k2",
    ]
    return {
        "cases": [
            _make_case("Extracted data-sku attributes", skus == exp_skus, exp_skus, skus),
            _make_case("Extracted product href URLs", urls == exp_urls, exp_urls, urls),
        ],
        "stdout": res.stdout,
    }


def eval_s2_pandas_query_students(code: str) -> dict[str, Any]:
    df = load_university_students()
    res = execute_code(code, extra_globals={"students": df.copy()})
    if not res.success:
        return {"cases": [_make_case("Run Pandas query", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    fin = res.namespace.get("finance_honors")
    eng = res.namespace.get("eng_mid")
    exp_fin = df.query("major == 'Finance' and gpa > 3.5")
    exp_eng = df.query("major.str.contains('Engineering') and 2.5 <= gpa <= 3.5")
    ok1 = isinstance(fin, pd.DataFrame) and "student_id" in fin.columns and fin["student_id"].tolist() == exp_fin["student_id"].tolist()
    ok2 = isinstance(eng, pd.DataFrame) and "student_id" in eng.columns and eng["student_id"].tolist() == exp_eng["student_id"].tolist()
    return {
        "cases": [
            _make_case("Finance majors with GPA > 3.5", ok1, exp_fin["name"].tolist(), fin["name"].tolist() if isinstance(fin, pd.DataFrame) else type(fin).__name__),
            _make_case("Engineering majors with 2.5 <= GPA <= 3.5", ok2, exp_eng["name"].tolist(), eng["name"].tolist() if isinstance(eng, pd.DataFrame) else type(eng).__name__),
        ],
        "stdout": res.stdout,
    }


def eval_s2_pandas_medals_groupby(code: str) -> dict[str, Any]:
    medals = load_medals()
    res = execute_code(code, extra_globals={"medals": medals.copy()})
    if not res.success:
        return {"cases": [_make_case("Run Pandas groupby", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    result = res.namespace.get("country_totals")
    exp = medals.groupby("country")["total"].sum().sort_values(ascending=False)
    ok = False
    if isinstance(result, pd.Series):
        ok = list(result.index) == list(exp.index) and list(result.values) == list(exp.values)
    elif isinstance(result, pd.DataFrame):
        # Accept DataFrame with country as index or column and total sorted descending
        if "total" in result.columns:
            vals = result["total"].tolist()
            ok = vals == list(exp.values)
    return {
        "cases": [_make_case("Total medals by country sorted descending", ok, exp.to_dict(), result.to_dict() if hasattr(result, "to_dict") else result)],
        "stdout": res.stdout,
    }


def eval_s2_streamlit_session_state(code: str) -> dict[str, Any]:
    cases = []
    # Run 1: button NOT clicked
    st1 = MockSt(widget_overrides={"button": False})
    res1 = execute_code(code, extra_globals={"st": st1})
    if not res1.success:
        return {"cases": [_make_case("Run Streamlit code", False, detail=res1.error)], "fatal_error": res1.error, "stdout": res1.stdout}
    cases.append(_make_case("Initial count == 0 when not clicked", st1.session_state.get("count") == 0, 0, st1.session_state.get("count")))

    # Run 2: button clicked with existing state count=2
    st2 = MockSt(widget_overrides={"button": True}, initial_session_state={"count": 2})
    res2 = execute_code(code, extra_globals={"st": st2})
    cases.append(_make_case("Increments count from 2 -> 3 on click", res2.success and st2.session_state.get("count") == 3, 3, st2.session_state.get("count")))
    wrote_count = any("3" in " ".join(str(a) for a in o.get("args", ())) + o.get("body", "") for o in st2.output_calls)
    cases.append(_make_case("Displays updated count via st.write/markdown", wrote_count, "Displays '3'", [o.get("args") or o.get("body") for o in st2.output_calls]))
    return {"cases": cases, "stdout": res2.stdout}


# ---------------- SECTION 3 EVALUATORS ----------------

def eval_s3_critic_reviews(code: str) -> dict[str, Any]:
    res = execute_code(code, extra_globals={"response": MockResponse(CRITIC_REVIEWS_HTML)})
    if not res.success:
        return {"cases": [_make_case("Execute scraper", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    ns = res.namespace
    names = ns.get("critic_name")
    dates = ns.get("review_date")
    quotes = ns.get("review_quote")
    links = ns.get("review_link")

    exp_names = ["Brian Grubb", "Carlos Valladares", "Rob Owen", "Robert Rorke", "Verne Gay"]
    exp_dates = ["Oct 31, 2018"] * 5
    exp_links = [
        "https://uproxx.com/tv/house-of-cards-season-6-review/",
        "https://datebook.sfchronicle.com/movies-tv/about-time-the-deck-crumbles",
        "https://www.post-gazette.com/ae/tv-radio/2018/10/31/house-of-cards",
        "https://nypost.com/2018/10/31/house-of-cards-season-6-review/",
        "https://www.newsday.com/entertainment/tv/house-of-cards-review",
    ]
    exp_quotes_start = [
        "House of Cards is off to a much better start",
        "As the first made-to-binge show is finally over",
        "Claire as the lead offers a different perspective",
        "While serving up a new batch of so-so operatives",
        "Claire's turn and she makes it count.",
    ]
    quotes_ok = isinstance(quotes, list) and len(quotes) == 5 and all(
        isinstance(q, str) and q.startswith(prefix) for q, prefix in zip(quotes, exp_quotes_start)
    )
    return {
        "cases": [
            _make_case("critic_name (5 critics)", names == exp_names, exp_names, names),
            _make_case("review_date (5 dates)", dates == exp_dates, exp_dates, dates),
            _make_case("review_quote (5 stripped quotes)", quotes_ok, exp_quotes_start, [str(q)[:45] for q in quotes] if isinstance(quotes, list) else quotes),
            _make_case("review_link (5 Full Review URLs, not critic profile links)", links == exp_links, exp_links, links),
        ],
        "stdout": res.stdout,
    }


def eval_s3_penguins_dashboard(code: str) -> dict[str, Any]:
    df = load_penguins()
    cases = []

    # Scenario 1: All species, 30..60
    st1 = MockSt(widget_overrides={"selectbox": "All", "slider": (30, 60)})
    res1 = execute_code(code, extra_globals={"st": st1, "penguins_df": df.copy()})
    if not res1.success:
        return {"cases": [_make_case("Run Streamlit dashboard", False, detail=res1.error)], "fatal_error": res1.error, "stdout": res1.stdout}

    sb_calls = [w for w in st1.widget_calls if w["kind"] == "selectbox"]
    sl_calls = [w for w in st1.widget_calls if w["kind"] == "slider"]
    bc_calls = [c for c in st1.chart_calls if c["kind"] == "bar_chart"]

    sb_ok = len(sb_calls) >= 1 and all(opt in sb_calls[0]["options"] for opt in ["All", "Adelie", "Gentoo", "Chinstrap"])
    sl_ok = len(sl_calls) >= 1 and sl_calls[0].get("min_value") == 30 and sl_calls[0].get("max_value") == 60
    cases.append(_make_case("Selectbox has ['All', 'Adelie', 'Gentoo', 'Chinstrap']", sb_ok, ["All", "Adelie", "Gentoo", "Chinstrap"], sb_calls[0]["options"] if sb_calls else "missing"))
    cases.append(_make_case("Slider covers 30 to 60 mm", sl_ok, "min=30, max=60", sl_calls[0] if sl_calls else "missing"))

    exp1 = df.query("30 <= bill_length_mm <= 60")
    actual_df1 = res1.namespace.get("filtered_df")
    df1_ok = isinstance(actual_df1, pd.DataFrame) and len(actual_df1) == len(exp1)
    cases.append(_make_case("Filter: All species & 30-60mm", df1_ok, f"{len(exp1)} rows", len(actual_df1) if isinstance(actual_df1, pd.DataFrame) else type(actual_df1).__name__))

    # Scenario 2: Adelie, 35..40
    st2 = MockSt(widget_overrides={"selectbox": "Adelie", "slider": (35, 40)})
    res2 = execute_code(code, extra_globals={"st": st2, "penguins_df": df.copy()})
    exp2 = df.query("species == 'Adelie' and 35 <= bill_length_mm <= 40")
    actual_df2 = res2.namespace.get("filtered_df")
    df2_ok = res2.success and isinstance(actual_df2, pd.DataFrame) and len(actual_df2) == len(exp2) and set(actual_df2["species"].unique()) <= {"Adelie"}
    cases.append(_make_case("Filter: Adelie & 35-40mm", df2_ok, f"{len(exp2)} Adelie rows", len(actual_df2) if isinstance(actual_df2, pd.DataFrame) else res2.error))

    bc_calls2 = [c for c in st2.chart_calls if c["kind"] == "bar_chart"]
    bc_data_ok = (
        len(bc_calls) >= 1
        and isinstance(bc_calls[0].get("data"), pd.DataFrame)
        and len(bc_calls[0]["data"]) == len(exp1)
        and len(bc_calls2) >= 1
        and isinstance(bc_calls2[0].get("data"), pd.DataFrame)
        and len(bc_calls2[0]["data"]) == len(exp2)
    )
    bc_ok = len(bc_calls) >= 1 and bc_calls[0].get("x") == "species" and bc_calls[0].get("y") == "bill_length_mm" and bc_data_ok
    cases.append(_make_case("st.bar_chart plots filtered data with x='species', y='bill_length_mm'", bc_ok, f"bar_chart(filtered_df [{len(exp2)} Adelie rows], x='species', y='bill_length_mm')", bc_calls[0] if bc_calls else "missing"))

    return {"cases": cases, "stdout": res1.stdout}


def eval_s3_festival_winner(code: str) -> dict[str, Any]:
    res = execute_code(code)
    if not res.success:
        return {"cases": [_make_case("Define get_winning_movie", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    fn = res.namespace.get("get_winning_movie")
    if not callable(fn):
        return {"cases": [_make_case("Function definition", False, detail="Function `get_winning_movie` not found.")]}
    forms1 = [
        [9, 8, 10, 7, 6],
        [8.5, 8, 9, 8, 7],
        [9, 8.5, 9.5, 7.5, 6],
        [8, 9, 10, 8, 7],
    ]
    # Movie index 2 has avg (10+9+9.5+10)/4 = 9.625 -> Movie 3 (1-based index 3)
    forms2 = [
        [5, 4, 3],
        [4, 5, 2],
        [5, 3, 1],
    ]
    # Movie index 0 has avg 14/3 = 4.67 -> Movie 1 (1-based)
    cases = []
    for label, inp, exp in [
        ("Film Festival 4x5 dataset (1-based movie # & avg)", forms1, (3, 9.625)),
        ("3x3 dataset (1-based movie # & avg)", forms2, (1, 14 / 3)),
    ]:
        try:
            out = call_with_timeout(fn, inp)
            ok = isinstance(out, tuple) and len(out) == 2 and out[0] == exp[0] and abs(out[1] - exp[1]) < 1e-4
            cases.append(_make_case(label, ok, exp, out))
        except Exception as exc:
            cases.append(_make_case(label, False, exp, f"Raised {type(exc).__name__}: {exc}"))
    return {"cases": cases, "stdout": res.stdout}


def eval_s3_isom_exams(code: str) -> dict[str, Any]:
    res = execute_code(code, extra_globals={"response": MockResponse(ISOM_EXAMS_HTML)})
    if not res.success:
        return {"cases": [_make_case("Run ISOM exam scraper", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}
    df = res.namespace.get("exam_df")
    if not isinstance(df, pd.DataFrame):
        return {"cases": [_make_case("exam_df is a DataFrame", False, "pd.DataFrame", type(df).__name__)], "stdout": res.stdout}
    cases = []
    expected_codes = ["ISOM 1400", "ISOM 2500", "ISOM 3400", "ISOM 4720"]
    cases.append(_make_case(
        "Filtered UG (<5000) & skipped no-exam (ISOM 3330)",
        "Course Code" in df.columns and df["Course Code"].tolist() == expected_codes,
        expected_codes,
        df["Course Code"].tolist() if "Course Code" in df.columns else list(df.columns),
    ))
    expected_teams = ["IS", "OM", "IS", "OM"]
    cases.append(_make_case(
        "Classified IS (<500) vs OM (>=500)",
        "Course Team" in df.columns and df["Course Team"].tolist() == expected_teams,
        expected_teams,
        df["Course Team"].tolist() if "Course Team" in df.columns else "missing Course Team",
    ))
    expected_venues = [
        "G001, CYT Bldg; G002, CYT Bldg",
        "S H Ho Sports Hall",
        "LG1 Table Tennis Room",
        "G005, LSK Bldg; G010, LSK Bldg; G021, LSK Bldg",
    ]
    cases.append(_make_case(
        "Multi-venue <br> joined with '; '",
        "Exam Venue" in df.columns and df["Exam Venue"].tolist() == expected_venues,
        expected_venues,
        df["Exam Venue"].tolist() if "Exam Venue" in df.columns else "missing Exam Venue",
    ))
    expected_starts = ["04:30PM", "08:30AM", "09:00AM", "12:30PM"]
    cases.append(_make_case(
        "Exam Start Time split cleanly",
        "Exam Start Time" in df.columns and df["Exam Start Time"].tolist() == expected_starts,
        expected_starts,
        df["Exam Start Time"].tolist() if "Exam Start Time" in df.columns else "missing Exam Start Time",
    ))
    return {"cases": cases, "stdout": res.stdout}


def eval_s3_retail_pandas(code: str) -> dict[str, Any]:
    orders = load_retail_orders()
    res = execute_code(code, extra_globals={"orders": orders.copy()})
    if not res.success:
        return {"cases": [_make_case("Run retail analytics", False, detail=res.error)], "fatal_error": res.error, "stdout": res.stdout}

    df_calc = orders.copy()
    df_calc["net_revenue"] = df_calc["unit_price"] * df_calc["quantity"] * (1 - df_calc["discount_pct"] / 100)
    exp_gold = df_calc.query("customer_tier == 'Gold'")
    exp_reg = exp_gold.groupby("region")["net_revenue"].sum().sort_values(ascending=False)

    gold_orders = res.namespace.get("gold_orders")
    region_rev = res.namespace.get("region_revenue")
    top_row = res.namespace.get("top_region")

    ok1 = (
        isinstance(gold_orders, pd.DataFrame)
        and len(gold_orders) == len(exp_gold)
        and "net_revenue" in gold_orders.columns
        and abs(float(gold_orders["net_revenue"].sum()) - float(exp_gold["net_revenue"].sum())) < 1e-2
    )
    ok2 = False
    if isinstance(region_rev, pd.Series):
        ok2 = list(region_rev.index) == list(exp_reg.index) and all(abs(a - b) < 1e-2 for a, b in zip(region_rev.values, exp_reg.values))
    elif isinstance(region_rev, pd.DataFrame) and "net_revenue" in region_rev.columns:
        ok2 = all(abs(a - b) < 1e-2 for a, b in zip(region_rev["net_revenue"].tolist(), exp_reg.values))

    ok3 = top_row == exp_reg.index[0]
    return {
        "cases": [
            _make_case("net_revenue column & Gold tier query", ok1, f"{len(exp_gold)} Gold rows", len(gold_orders) if isinstance(gold_orders, pd.DataFrame) else type(gold_orders).__name__),
            _make_case("region_revenue grouped & sorted descending", ok2, exp_reg.to_dict(), region_rev.to_dict() if hasattr(region_rev, "to_dict") else region_rev),
            _make_case("top_region equals highest-revenue Gold region", ok3, exp_reg.index[0], top_row),
        ],
        "stdout": res.stdout,
    }


def eval_s3_stock_dashboard(code: str) -> dict[str, Any]:
    stocks = load_stocks()
    cases = []

    # Scenario 1: checkbox True (whole period), AAPL + AMZN
    st1 = MockSt(widget_overrides={
        "multiselect": ["AAPL", "AMZN"],
        "checkbox": True,
        "slider": 2005,
    })
    res1 = execute_code(code, extra_globals={"st": st1, "stocks": stocks.copy()})
    if not res1.success:
        return {"cases": [_make_case("Run Stock Dashboard", False, detail=res1.error)], "fatal_error": res1.error, "stdout": res1.stdout}

    ms = [w for w in st1.widget_calls if w["kind"] == "multiselect"]
    cb = [w for w in st1.widget_calls if w["kind"] == "checkbox"]
    sl = [w for w in st1.widget_calls if w["kind"] == "slider"]
    lc1 = [c for c in st1.chart_calls if c["kind"] == "line_chart"]

    cases.append(_make_case("Uses st.sidebar & multiselect/checkbox/slider", len(ms) >= 1 and len(cb) >= 1 and len(sl) >= 1, "multiselect+checkbox+slider", f"ms={len(ms)}, cb={len(cb)}, sl={len(sl)}"))
    exp1 = stocks.query("symbol in ['AAPL', 'AMZN']")
    cd1 = res1.namespace.get("chart_data")
    cases.append(_make_case("Whole-period filter (active=True)", isinstance(cd1, pd.DataFrame) and len(cd1) == len(exp1), len(exp1), len(cd1) if isinstance(cd1, pd.DataFrame) else type(cd1).__name__))

    # Scenario 2: checkbox False, year=2006, ['IBM', 'MSFT']
    st2 = MockSt(widget_overrides={
        "multiselect": ["IBM", "MSFT"],
        "checkbox": False,
        "slider": 2006,
    })
    res2 = execute_code(code, extra_globals={"st": st2, "stocks": stocks.copy()})
    exp2 = stocks.query("date < '2007-01-01' and date >= '2006-01-01' and symbol in ['IBM', 'MSFT']")
    cd2 = res2.namespace.get("chart_data")
    cases.append(_make_case("Single-year filter (active=False, year=2006)", res2.success and isinstance(cd2, pd.DataFrame) and len(cd2) == len(exp2), len(exp2), len(cd2) if isinstance(cd2, pd.DataFrame) else res2.error))

    lc_ok = len(lc1) >= 1 and lc1[0].get("x") == "date" and lc1[0].get("y") == "price" and lc1[0].get("color") == "symbol"
    cases.append(_make_case("st.line_chart(chart_data, x='date', y='price', color='symbol')", lc_ok, "line_chart with x=date, y=price, color=symbol", lc1[0] if lc1 else "missing"))
    return {"cases": cases, "stdout": res1.stdout}


EVALUATORS = {
    "eval_s2_profit_zip": eval_s2_profit_zip,
    "eval_s2_swap_dict": eval_s2_swap_dict,
    "eval_s2_safe_divide": eval_s2_safe_divide,
    "eval_s2_build_menu": eval_s2_build_menu,
    "eval_s2_fstring_invoice": eval_s2_fstring_invoice,
    "eval_s2_string_slicing": eval_s2_string_slicing,
    "eval_s2_word_freq": eval_s2_word_freq,
    "eval_s2_lambda_sort": eval_s2_lambda_sort,
    "eval_s2_kwargs_discount": eval_s2_kwargs_discount,
    "eval_s2_inventory_class": eval_s2_inventory_class,
    "eval_s2_bank_account_class": eval_s2_bank_account_class,
    "eval_s2_bs4_catalog": eval_s2_bs4_catalog,
    "eval_s2_bs4_select_links": eval_s2_bs4_select_links,
    "eval_s2_pandas_query_students": eval_s2_pandas_query_students,
    "eval_s2_pandas_medals_groupby": eval_s2_pandas_medals_groupby,
    "eval_s2_streamlit_session_state": eval_s2_streamlit_session_state,
    "eval_s3_critic_reviews": eval_s3_critic_reviews,
    "eval_s3_penguins_dashboard": eval_s3_penguins_dashboard,
    "eval_s3_festival_winner": eval_s3_festival_winner,
    "eval_s3_isom_exams": eval_s3_isom_exams,
    "eval_s3_retail_pandas": eval_s3_retail_pandas,
    "eval_s3_stock_dashboard": eval_s3_stock_dashboard,
}
