"""Hands-on practical lab challenges for Mode 1 across Topics 1-8 (extra-deep T6, T7, T8)."""
from __future__ import annotations

from typing import Any
import pandas as pd

from data.datasets import load_medals, load_taiko
from data.html_fixtures import COUNTRIES_HTML, ECOMMERCE_CATALOG_HTML
from engine.sandbox import MockResponse, call_with_timeout, execute_code


def _case(name: str, passed: bool, expected: Any = None, actual: Any = None) -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "expected": "" if expected is None else repr(expected)[:180],
        "actual": "" if actual is None else repr(actual)[:180],
    }


# ---------------- TOPIC 6 LAB CHALLENGES ----------------
def verify_t6_countries(code: str) -> list[dict[str, Any]]:
    res = execute_code(code, extra_globals={"response": MockResponse(COUNTRIES_HTML)})
    if not res.success:
        return [_case("Execute code", False, "No errors", res.error)]
    df = res.namespace.get("countries_df")
    if not isinstance(df, pd.DataFrame):
        return [_case("Create DataFrame `countries_df`", False, "pd.DataFrame", type(df).__name__)]
    ok_rows = len(df) == 5
    ok_cols = all(c in df.columns for c in ["Country", "Capital", "Population", "Area"])
    ok_jp = False
    if ok_cols and "Japan" in df["Country"].values:
        try:
            pop_val = df.loc[df["Country"] == "Japan", "Population"].iloc[0]
            area_val = df.loc[df["Country"] == "Japan", "Area"].iloc[0]
            ok_jp = (
                pd.api.types.is_integer_dtype(df["Population"])
                and pd.api.types.is_numeric_dtype(df["Area"])
                and int(pop_val) == 127288000
                and abs(float(area_val) - 377835.0) < 1e-2
            )
        except Exception:
            ok_jp = False
    return [
        _case("5 countries extracted", ok_rows, 5, len(df)),
        _case("Columns: Country, Capital, Population, Area", ok_cols, ["Country", "Capital", "Population", "Area"], list(df.columns)),
        _case("Japan population == 127288000 (int) & Area numeric", ok_jp, "127288000 (int), 377835.0 (float)", df.to_dict("records")[:2]),
    ]


def verify_t6_ecommerce(code: str) -> list[dict[str, Any]]:
    res = execute_code(code, extra_globals={"response": MockResponse(ECOMMERCE_CATALOG_HTML)})
    if not res.success:
        return [_case("Execute code", False, "No errors", res.error)]
    in_stock = res.namespace.get("in_stock_skus")
    avg_rating = res.namespace.get("avg_rating")
    exp_skus = ["SKU-101", "SKU-102", "SKU-104", "SKU-105"]
    exp_avg = round((4.8 + 4.9 + 4.6 + 4.7 + 4.5) / 5, 2)
    return [
        _case("in_stock_skus (excludes SKU-103 Out of Stock)", in_stock == exp_skus, exp_skus, in_stock),
        _case("avg_rating across all 5 products == 4.7", isinstance(avg_rating, (int, float)) and abs(avg_rating - exp_avg) < 1e-3, exp_avg, avg_rating),
    ]


T6_LABS = [
    {
        "id": "LAB_T6_COUNTRIES",
        "title": "Lab 6A: Countries of the World -> DataFrame (Topic 6)",
        "fixture_key": "countries",
        "instructions": (
            "Parse `response.content` (`COUNTRIES_HTML`) with BeautifulSoup and build a Pandas DataFrame `countries_df` "
            "with columns `['Country', 'Capital', 'Population', 'Area']`, where `Population` is `int` and `Area` is `float`."
        ),
        "starter": (
            "soup = BeautifulSoup(response.content, 'html.parser')\n"
            "rows = []\n"
            "for block in soup.select('div.country'):\n"
            "    name = block.select_one('h3.country-name').get_text(strip=True)\n"
            "    # Extract capital, population (int), area (float)\n"
            "    pass\n"
            "countries_df = pd.DataFrame(rows)\n"
        ),
        "solution": (
            "soup = BeautifulSoup(response.content, 'html.parser')\n"
            "rows = []\n"
            "for block in soup.select('div.country'):\n"
            "    rows.append({\n"
            "        'Country': block.select_one('h3.country-name').get_text(strip=True),\n"
            "        'Capital': block.select_one('span.country-capital').get_text(strip=True),\n"
            "        'Population': int(block.select_one('span.country-population').get_text(strip=True)),\n"
            "        'Area': float(block.select_one('span.country-area').get_text(strip=True)),\n"
            "    })\n"
            "countries_df = pd.DataFrame(rows)\n"
        ),
        "verifier": verify_t6_countries,
    },
    {
        "id": "LAB_T6_ECOMMERCE",
        "title": "Lab 6B: TechHub Storefront Filtering & Attribute Extraction",
        "fixture_key": "ecommerce",
        "instructions": (
            "From `ECOMMERCE_CATALOG_HTML` (`response.content`), compute:\n"
            "1. `in_stock_skus`: list of `data-sku` strings ONLY for cards whose stock paragraph has class `in-stock`.\n"
            "2. `avg_rating`: average `float(rating['data-score'])` across all 5 cards."
        ),
        "starter": (
            "soup = BeautifulSoup(response.content, 'html.parser')\n"
            "in_stock_skus = []\n"
            "ratings = []\n"
            "# Loop over div.product-card\n"
            "avg_rating = 0.0\n"
        ),
        "solution": (
            "soup = BeautifulSoup(response.content, 'html.parser')\n"
            "in_stock_skus = []\n"
            "ratings = []\n"
            "for card in soup.select('div.product-card'):\n"
            "    if card.select_one('p.in-stock'):\n"
            "        in_stock_skus.append(card.get('data-sku'))\n"
            "    ratings.append(float(card.select_one('div.rating').get('data-score')))\n"
            "avg_rating = sum(ratings) / len(ratings)\n"
        ),
        "verifier": verify_t6_ecommerce,
    },
]


# ---------------- TOPIC 7 LAB CHALLENGES ----------------
def verify_t7_medals(code: str) -> list[dict[str, Any]]:
    medals = load_medals()
    res = execute_code(code, extra_globals={"medals": medals.copy()})
    if not res.success:
        return [_case("Execute code", False, "No errors", res.error)]
    gold_top = res.namespace.get("gold_by_country")
    paris_df = res.namespace.get("paris_2024")
    exp_gold = medals.query("type == 'Gold'").groupby("country")["total"].sum().sort_values(ascending=False)
    exp_paris = medals.query("city == 'Paris'")
    ok_gold = False
    if isinstance(gold_top, pd.Series):
        ok_gold = list(gold_top.index) == list(exp_gold.index) and list(gold_top.values) == list(exp_gold.values)
    elif isinstance(gold_top, pd.DataFrame) and "total" in gold_top.columns:
        ok_gold = gold_top["total"].tolist() == list(exp_gold.values)
    ok_paris = isinstance(paris_df, pd.DataFrame) and len(paris_df) == len(exp_paris)
    return [
        _case("gold_by_country sorted descending", ok_gold, exp_gold.to_dict(), gold_top.to_dict() if hasattr(gold_top, "to_dict") else gold_top),
        _case("paris_2024 contains 9 rows", ok_paris, len(exp_paris), len(paris_df) if isinstance(paris_df, pd.DataFrame) else type(paris_df).__name__),
    ]


def verify_t7_taiko(code: str) -> list[dict[str, Any]]:
    df = load_taiko()
    res = execute_code(code, extra_globals={"taiko": df.copy()})
    if not res.success:
        return [_case("Execute code", False, "No errors", res.error)]
    cat_summary = res.namespace.get("cat_summary")
    hard_pops = res.namespace.get("hard_pops")
    exp_sum = df.groupby("Category")["Extreme"].mean().sort_values(ascending=False)
    exp_hp = df.query("Category == 'Pops' and Extreme >= 9")
    ok1 = (
        isinstance(cat_summary, pd.Series)
        and list(cat_summary.index) == list(exp_sum.index)
        and all(abs(float(a) - float(b)) < 1e-4 for a, b in zip(cat_summary.values, exp_sum.values))
    )
    ok2 = isinstance(hard_pops, pd.DataFrame) and len(hard_pops) == len(exp_hp)
    return [
        _case("cat_summary: mean Extreme rating by Category (sorted desc)", ok1, list(exp_sum.index[:3]), list(cat_summary.index[:3]) if isinstance(cat_summary, pd.Series) else type(cat_summary).__name__),
        _case("hard_pops: Pops songs with Extreme >= 9", ok2, len(exp_hp), len(hard_pops) if isinstance(hard_pops, pd.DataFrame) else type(hard_pops).__name__),
    ]


T7_LABS = [
    {
        "id": "LAB_T7_MEDALS",
        "title": "Lab 7A: Olympic Medals Split-Apply-Combine",
        "dataset_key": "medals",
        "instructions": (
            "Using `medals` (`year, country, total, type, city`):\n"
            "1. Compute `gold_by_country`: Series of total `'Gold'` medals per country, sorted descending.\n"
            "2. Compute `paris_2024`: DataFrame filtered to `city == 'Paris'` using `.query()`."
        ),
        "starter": (
            "# Available: pd, medals (DataFrame)\n"
            "gold_by_country = medals.query(\"type == 'Gold'\").groupby(...)[...].sum().sort_values(...)\n"
            "paris_2024 = medals.query(...)\n"
        ),
        "solution": (
            "gold_by_country = medals.query(\"type == 'Gold'\").groupby('country')['total'].sum().sort_values(ascending=False)\n"
            "paris_2024 = medals.query(\"city == 'Paris'\")\n"
        ),
        "verifier": verify_t7_medals,
    },
    {
        "id": "LAB_T7_TAIKO",
        "title": "Lab 7B: Taiko Song Difficulty Analysis (Lab 12 Dataset)",
        "dataset_key": "taiko",
        "instructions": (
            "Using `taiko` (`Song Title, Category, Artist, Easy, Normal, Hard, Extreme, Extra Extreme`):\n"
            "1. Compute `cat_summary`: mean `'Extreme'` rating per `'Category'`, sorted descending.\n"
            "2. Compute `hard_pops`: songs in `'Pops'` category with `Extreme >= 9` using `.query()`."
        ),
        "starter": (
            "# Available: pd, taiko (DataFrame)\n"
            "cat_summary = ...\n"
            "hard_pops = ...\n"
        ),
        "solution": (
            "cat_summary = taiko.groupby('Category')['Extreme'].mean().sort_values(ascending=False)\n"
            "hard_pops = taiko.query(\"Category == 'Pops' and Extreme >= 9\")\n"
        ),
        "verifier": verify_t7_taiko,
    },
]


# ---------------- TOPIC 1-5 PRACTICAL LABS ----------------
def verify_t1_5_lab(code: str, fn_name: str, cases_fn) -> list[dict[str, Any]]:
    res = execute_code(code)
    if not res.success:
        return [_case("Compile & execute", False, "No errors", res.error)]
    fn = res.namespace.get(fn_name)
    if not callable(fn):
        return [_case(f"Define `{fn_name}`", False, "callable", type(fn).__name__)]
    try:
        return call_with_timeout(cases_fn, fn, timeout_sec=2.0)
    except Exception as exc:
        return [_case(f"Run `{fn_name}` tests", False, "No runtime errors", f"{type(exc).__name__}: {exc}")]


def _safe_case(name: str, expected: Any, fn_call, comparator=None) -> dict[str, Any]:
    try:
        actual = fn_call()
        ok = comparator(actual, expected) if comparator else (actual == expected)
        return _case(name, ok, expected, actual)
    except Exception as exc:
        return _case(name, False, expected, f"Raised {type(exc).__name__}: {exc}")


def _check_t1_discount(fn):
    return [
        _safe_case("format_receipt('Monitor', 2, 2400, 0.1) -> 'Monitor x2: $4320.00'", "Monitor x2: $4320.00", lambda: fn("Monitor", 2, 2400, 0.1)),
        _safe_case("format_receipt('Pen', 5, 12.5, 0.0) -> 'Pen x5: $62.50'", "Pen x5: $62.50", lambda: fn("Pen", 5, 12.5, 0.0)),
    ]


def _check_t2_cooccur(fn):
    try:
        out = fn([["A", "B", "C"], ["A", "B"]])
    except Exception as exc:
        return [_case("Run count_pairs", False, "{('A','B'): 2, ...}", f"Raised {type(exc).__name__}: {exc}")]
    if not isinstance(out, dict):
        return [_case("Return a dictionary", False, "dict", type(out).__name__)]
    return [
        _case("('A', 'B') count == 2", out.get(("A", "B")) == 2, 2, out.get(("A", "B"))),
        _case("('A', 'C') count == 1", out.get(("A", "C")) == 1, 1, out.get(("A", "C"))),
    ]


def _check_t3_first_score(fn):
    d = {"Alice": [85, 90], "Bob": []}
    return [
        _safe_case("Alice -> 85", 85, lambda: fn(d, "Alice")),
        _safe_case("Bob (empty list) -> -2", -2, lambda: fn(d, "Bob")),
        _safe_case("Charlie (missing key) -> -1", -1, lambda: fn(d, "Charlie")),
    ]


def _check_t4_moving(fn):
    return [
        _safe_case("Moving averages [10,20,30,40], w=2 -> [15.0, 25.0, 35.0]", [15.0, 25.0, 35.0], lambda: fn([10, 20, 30, 40], 2)),
    ]


def _check_t5_cart(cls):
    try:
        c = cls()
        c.add("Mouse", 200, 2)
        c.add("Pad", 50, 1)
    except Exception as exc:
        return [_case("ShoppingCart lifecycle (init/add)", False, "ShoppingCart with add/total/apply_discount", f"Raised {type(exc).__name__}: {exc}")]
    return [
        _safe_case("total() == 450", 450, lambda: c.total()),
        _safe_case("apply_discount(0.1) == 405.0", 405.0, lambda: c.apply_discount(0.1), comparator=lambda a, e: isinstance(a, (int, float)) and abs(a - e) < 1e-6),
    ]


PYTHON_T1_T5_LABS = [
    {
        "id": "LAB_T1_RECEIPT",
        "topic": 1,
        "title": "Topic 1 Lab: Formatted Business Receipt (f-strings)",
        "instructions": "Write `format_receipt(item, qty, price, discount)` returning `'<item> x<qty>: $<net_total_2dp>'` where `net_total = qty * price * (1 - discount)`.",
        "starter": "def format_receipt(item, qty, price, discount):\n    pass\n",
        "solution": "def format_receipt(item, qty, price, discount):\n    net = qty * price * (1 - discount)\n    return f\"{item} x{qty}: ${net:.2f}\"\n",
        "verifier": lambda code: verify_t1_5_lab(code, "format_receipt", _check_t1_discount),
    },
    {
        "id": "LAB_T2_COOCCUR",
        "topic": 2,
        "title": "Topic 2 Lab: Market Basket Co-occurrence (Assignment 4 Theme)",
        "instructions": "Write `count_pairs(transactions)` taking a 2D list of sorted product names (e.g. `[['A','B','C'], ['A','B']]`) and returning a dict mapping each `(item_i, item_j)` pair (`i < j`) to its co-occurrence count.",
        "starter": "def count_pairs(transactions):\n    counts = {}\n    # nested loop over each transaction\n    return counts\n",
        "solution": (
            "def count_pairs(transactions):\n"
            "    counts = {}\n"
            "    for tx in transactions:\n"
            "        for i in range(len(tx)):\n"
            "            for j in range(i + 1, len(tx)):\n"
            "                pair = (tx[i], tx[j])\n"
            "                counts[pair] = counts.get(pair, 0) + 1\n"
            "    return counts\n"
        ),
        "verifier": lambda code: verify_t1_5_lab(code, "count_pairs", _check_t2_cooccur),
    },
    {
        "id": "LAB_T3_LOOKUP",
        "topic": 3,
        "title": "Topic 3 Lab: Exception-Safe Gradebook Lookup (Revision Q3)",
        "instructions": "Write `get_first_score(scores, name)` returning `scores[name][0]`, or `-1` on `KeyError`, or `-2` on `IndexError`.",
        "starter": "def get_first_score(scores, name):\n    try:\n        return scores[name][0]\n    except KeyError:\n        pass\n",
        "solution": (
            "def get_first_score(scores, name):\n"
            "    try:\n"
            "        return scores[name][0]\n"
            "    except KeyError:\n"
            "        return -1\n"
            "    except IndexError:\n"
            "        return -2\n"
        ),
        "verifier": lambda code: verify_t1_5_lab(code, "get_first_score", _check_t3_first_score),
    },
    {
        "id": "LAB_T4_WINDOWS",
        "topic": 4,
        "title": "Topic 4 Lab: Sliding Window Moving Averages (Assignment 2 Theme)",
        "instructions": "Write `moving_avg(prices, window_size)` returning a list of window averages across `prices`.",
        "starter": "def moving_avg(prices, window_size):\n    pass\n",
        "solution": (
            "def moving_avg(prices, window_size):\n"
            "    return [\n"
            "        sum(prices[i:i + window_size]) / window_size\n"
            "        for i in range(len(prices) - window_size + 1)\n"
            "    ]\n"
        ),
        "verifier": lambda code: verify_t1_5_lab(code, "moving_avg", _check_t4_moving),
    },
    {
        "id": "LAB_T5_CART",
        "topic": 5,
        "title": "Topic 5 Lab: ShoppingCart Class with self & Methods",
        "instructions": "Define class `ShoppingCart` with `__init__(self)` initializing `self.items = []`, `add(self, name, price, qty=1)`, `total(self)` returning sum of `price * qty`, and `apply_discount(self, rate)` returning `total() * (1 - rate)`.",
        "starter": "class ShoppingCart:\n    def __init__(self):\n        self.items = []\n",
        "solution": (
            "class ShoppingCart:\n"
            "    def __init__(self):\n"
            "        self.items = []\n\n"
            "    def add(self, name, price, qty=1):\n"
            "        self.items.append((name, price, qty))\n\n"
            "    def total(self):\n"
            "        return sum(price * qty for _, price, qty in self.items)\n\n"
            "    def apply_discount(self, rate):\n"
            "        return self.total() * (1 - rate)\n"
        ),
        "verifier": lambda code: verify_t1_5_lab(code, "ShoppingCart", _check_t5_cart),
    },
]
