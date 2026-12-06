"""Section 2 (Fill-in-the-Blank, 5 pts each) and Section 3 (Problem-Solving, 10 pts each) question bank."""
from __future__ import annotations

SECTION2_QUESTIONS: list[dict] = [
    # ---------- TOPIC 1 ----------
    {
        "id": "S2_T1_01",
        "section": 2,
        "topic": 1,
        "points": 5,
        "paper": "A",
        "source": "Original Business Scenario",
        "title": "Invoice Line Formatter (f-strings)",
        "prompt": (
            "Complete the function `format_line(item, qty, unit_price)` so that it returns an invoice string "
            "with total price formatted to **2 decimal places**, e.g. `\"Laptop | Qty: 2 | Total: $9001.00\"`."
        ),
        "template": (
            "def format_line(item, qty, unit_price):\n"
            "    total = ___1___\n"
            "    return f\"{item} | Qty: {qty} | Total: ${___2___}\"\n"
        ),
        "blank_labels": {
            "1": "Compute line total",
            "2": "f-string expression & format specifier for 2 decimal places",
        },
        "sample_blanks": {"1": "qty * unit_price", "2": "total:.2f"},
        "alt_blanks": {"1": "unit_price * qty", "2": "qty * unit_price:.2f"},
        "reference_code": (
            "def format_line(item, qty, unit_price):\n"
            "    total = qty * unit_price\n"
            "    return f\"{item} | Qty: {qty} | Total: ${total:.2f}\"\n"
        ),
        "hints": [
            "Compute `qty * unit_price` first, then format `total` inside `{...}`.",
            "Remember the f-string format specifier syntax from Topic 1: `{expression:.2f}`.",
            "Blank 1: `qty * unit_price`; Blank 2: `total:.2f`.",
        ],
        "explanation": "Use `:.2f` inside the f-string placeholder to always render 2 decimal places.",
        "evaluator_key": "eval_s2_fstring_invoice",
    },
    {
        "id": "S2_T1_02",
        "section": 2,
        "topic": 1,
        "points": 5,
        "paper": "B",
        "source": "Original Business Scenario",
        "title": "SKU Parser (String Split & Type Conversion)",
        "prompt": (
            "Given SKU codes formatted like `\"HK-ELEC-2026\"`, complete `parse_sku(sku)` to return a tuple "
            "`(region, category, year)` where `year` is an **`int`** (e.g. `('HK', 'ELEC', 2026)`)."
        ),
        "template": (
            "def parse_sku(sku):\n"
            "    parts = ___1___\n"
            "    return (parts[0], parts[1], ___2___)\n"
        ),
        "blank_labels": {
            "1": "Split sku on '-'",
            "2": "Convert the year string to int",
        },
        "sample_blanks": {"1": "sku.split('-')", "2": "int(parts[2])"},
        "alt_blanks": {"1": "sku.strip().split('-')", "2": "int(parts[-1])"},
        "reference_code": (
            "def parse_sku(sku):\n"
            "    parts = sku.split('-')\n"
            "    return (parts[0], parts[1], int(parts[2]))\n"
        ),
        "hints": [
            "Use the string `.split()` method with `'-'` as separator.",
            "`parts[2]` is still a `str`; wrap it in `int(...)` to return an integer.",
            "Blank 1: `sku.split('-')`; Blank 2: `int(parts[2])`.",
        ],
        "explanation": "`.split('-')` returns a list of 3 strings, and `int(parts[2])` converts the year portion to an integer.",
        "evaluator_key": "eval_s2_string_slicing",
    },

    # ---------- TOPIC 2 ----------
    {
        "id": "S2_T2_01",
        "section": 2,
        "topic": 2,
        "points": 5,
        "paper": "A",
        "source": "Final Preparation",
        "title": "List Comprehension Profits",
        "prompt": (
            "Given `revenue` and `cost`, fill in the blank inside the list comprehension to create `profit` "
            "(the difference `revenue - cost` for each period)."
        ),
        "template": (
            "revenue = [30000, 50000, 70000, 90000]\n"
            "cost = [10000, 15000, 20000, 30000]\n"
            "profit = [___1___]\n"
        ),
        "blank_labels": {"1": "List comprehension body (e.g. using zip or range)"},
        "sample_blanks": {"1": "r - c for r, c in zip(revenue, cost)"},
        "alt_blanks": {"1": "revenue[i] - cost[i] for i in range(len(revenue))"},
        "reference_code": (
            "revenue = [30000, 50000, 70000, 90000]\n"
            "cost = [10000, 15000, 20000, 30000]\n"
            "profit = [r - c for r, c in zip(revenue, cost)]\n"
        ),
        "hints": [
            "You can pair elements of `revenue` and `cost` in parallel using `zip()` or iterate indices with `range(len(...))`.",
            "Try `[r - c for r, c in zip(revenue, cost)]`.",
            "Either `r - c for r, c in zip(revenue, cost)` or `revenue[i] - cost[i] for i in range(len(revenue))` works cleanly.",
        ],
        "explanation": "`zip(revenue, cost)` pairs corresponding revenue and cost values inside a list comprehension.",
        "evaluator_key": "eval_s2_profit_zip",
    },
    {
        "id": "S2_T2_02",
        "section": 2,
        "topic": 2,
        "points": 5,
        "paper": "A",
        "source": "Final Preparation",
        "title": "Swap Dictionary Keys and Values",
        "prompt": (
            "Create a function `swap_keys_values(dictionary)` that returns a new dictionary swapping keys and values. "
            "For example, `swap_keys_values({'a': 1, 'b': 2, 'c': 7})` returns `{1: 'a', 2: 'b', 7: 'c'}`."
        ),
        "template": (
            "def swap_keys_values(dictionary):\n"
            "    swapped_dictionary = ___1___\n"
            "    for item in ___2___:\n"
            "        ___3___\n"
            "    return swapped_dictionary\n"
        ),
        "blank_labels": {
            "1": "Initialize empty dictionary",
            "2": "Iterate dictionary items (or keys)",
            "3": "Assign swapped key-value entry",
        },
        "sample_blanks": {
            "1": "{}",
            "2": "dictionary.items()",
            "3": "swapped_dictionary[item[1]] = item[0]",
        },
        "alt_blanks": {
            "1": "dict()",
            "2": "dictionary",
            "3": "swapped_dictionary[dictionary[item]] = item",
        },
        "reference_code": (
            "def swap_keys_values(dictionary):\n"
            "    swapped_dictionary = {}\n"
            "    for item in dictionary.items():\n"
            "        swapped_dictionary[item[1]] = item[0]\n"
            "    return swapped_dictionary\n"
        ),
        "hints": [
            "Start with an empty dict `{}` and loop over `dictionary.items()` (each `item` is a `(key, value)` tuple).",
            "If `item` is `(key, value)`, then `item[1]` is the value and `item[0]` is the key.",
            "Blank 1: `{}`; Blank 2: `dictionary.items()`; Blank 3: `swapped_dictionary[item[1]] = item[0]`.",
        ],
        "explanation": "`.items()` yields `(key, value)` pairs; assigning `swapped_dictionary[item[1]] = item[0]` flips each pair.",
        "evaluator_key": "eval_s2_swap_dict",
    },
    {
        "id": "S2_T2_03",
        "section": 2,
        "topic": 2,
        "points": 5,
        "paper": "B",
        "source": "Final Preparation",
        "title": "Case-Insensitive Word Frequency Counter",
        "prompt": (
            "Complete `count_words(text)` to return a dictionary mapping each lowercased word in `text` "
            "to its frequency count using `.get()`."
        ),
        "template": (
            "def count_words(text):\n"
            "    counts = {}\n"
            "    for word in ___1___:\n"
            "        counts[word] = ___2___\n"
            "    return counts\n"
        ),
        "blank_labels": {
            "1": "Split lowercased text into words",
            "2": "Increment existing count using .get()",
        },
        "sample_blanks": {
            "1": "text.lower().split()",
            "2": "counts.get(word, 0) + 1",
        },
        "alt_blanks": {
            "1": "[w.lower() for w in text.split()]",
            "2": "counts[word] + 1 if word in counts else 1",
        },
        "reference_code": (
            "def count_words(text):\n"
            "    counts = {}\n"
            "    for word in text.lower().split():\n"
            "        counts[word] = counts.get(word, 0) + 1\n"
            "    return counts\n"
        ),
        "hints": [
            "Normalize case with `.lower()` before or after `.split()`.",
            "Use `counts.get(word, 0) + 1` to safely default missing keys to `0`.",
            "Blank 1: `text.lower().split()`; Blank 2: `counts.get(word, 0) + 1`.",
        ],
        "explanation": "`text.lower().split()` splits lowercased words, and `counts.get(word, 0) + 1` accumulates counts cleanly.",
        "evaluator_key": "eval_s2_word_freq",
    },

    # ---------- TOPIC 3 ----------
    {
        "id": "S2_T3_01",
        "section": 2,
        "topic": 3,
        "points": 5,
        "paper": "A",
        "source": "Revision Questions",
        "title": "Safe Division (try / except / else / finally)",
        "prompt": (
            "Complete `safe_divide(a, b)`: catch `TypeError` -> return `\"Invalid input type\"`; "
            "catch `ZeroDivisionError` -> return `\"Cannot divide by zero\"`; if no error, print `\"Division successful\"` and return `result`; "
            "and always print `\"Operation complete\"` in `finally`."
        ),
        "template": (
            "def safe_divide(a, b):\n"
            "    try:\n"
            "        result = a / b\n"
            "    except ___1___:\n"
            "        return \"Invalid input type\"\n"
            "    except ___2___:\n"
            "        return \"Cannot divide by zero\"\n"
            "    ___3___:\n"
            "        print(\"Division successful\")\n"
            "        return result\n"
            "    ___4___:\n"
            "        print(\"Operation complete\")\n"
        ),
        "blank_labels": {
            "1": "Exception class for non-numeric input",
            "2": "Exception class for division by 0",
            "3": "Clause that runs only when try succeeds",
            "4": "Clause that always runs",
        },
        "sample_blanks": {
            "1": "TypeError",
            "2": "ZeroDivisionError",
            "3": "else",
            "4": "finally",
        },
        "reference_code": (
            "def safe_divide(a, b):\n"
            "    try:\n"
            "        result = a / b\n"
            "    except TypeError:\n"
            "        return \"Invalid input type\"\n"
            "    except ZeroDivisionError:\n"
            "        return \"Cannot divide by zero\"\n"
            "    else:\n"
            "        print(\"Division successful\")\n"
            "        return result\n"
            "    finally:\n"
            "        print(\"Operation complete\")\n"
        ),
        "hints": [
            "Check the exact exception names in Topic 3 Review Guide: `TypeError` and `ZeroDivisionError`.",
            "In `try/except`, `else` runs only if no exception occurred, and `finally` always runs.",
            "Blanks: `TypeError`, `ZeroDivisionError`, `else`, `finally`.",
        ],
        "explanation": "`else` runs only on success; `finally` executes even when `return` is reached inside `try`/`except`/`else`.",
        "evaluator_key": "eval_s2_safe_divide",
    },
    {
        "id": "S2_T3_02",
        "section": 2,
        "topic": 3,
        "points": 5,
        "paper": "B",
        "source": "Revision Questions",
        "title": "Numbered Menu Builder (enumerate with start=1)",
        "prompt": (
            "Complete `build_menu(items)` using `enumerate(..., start=1)` so `build_menu(['pen', 'notebook', 'eraser'])` "
            "returns `{'Item 1': 'pen', 'Item 2': 'notebook', 'Item 3': 'eraser'}`."
        ),
        "template": (
            "def build_menu(items):\n"
            "    menu = {}\n"
            "    for ___1___ in ___2___:\n"
            "        menu[___3___] = item\n"
            "    return menu\n"
        ),
        "blank_labels": {
            "1": "Loop unpacking variables (e.g. idx, item)",
            "2": "enumerate call starting at 1",
            "3": "f-string key 'Item <n>'",
        },
        "sample_blanks": {
            "1": "idx, item",
            "2": "enumerate(items, start=1)",
            "3": "f'Item {idx}'",
        },
        "alt_blanks": {
            "1": "n, item",
            "2": "enumerate(items, 1)",
            "3": '"Item " + str(n)',
        },
        "reference_code": (
            "def build_menu(items):\n"
            "    menu = {}\n"
            "    for idx, item in enumerate(items, start=1):\n"
            "        menu[f'Item {idx}'] = item\n"
            "    return menu\n"
        ),
        "hints": [
            "Note the assignment line uses `item`, so unpack `(idx, item)` in the `for` header.",
            "`enumerate(items, start=1)` starts numbering at 1 instead of 0.",
            "Blank 1: `idx, item`; Blank 2: `enumerate(items, start=1)`; Blank 3: `f'Item {idx}'`.",
        ],
        "explanation": "`enumerate(items, start=1)` yields `(1, items[0]), (2, items[1]), ...`, which builds `'Item 1'`, `'Item 2'`, etc.",
        "evaluator_key": "eval_s2_build_menu",
    },

    # ---------- TOPIC 4 ----------
    {
        "id": "S2_T4_01",
        "section": 2,
        "topic": 4,
        "points": 5,
        "paper": "A",
        "source": "Final Preparation",
        "title": "Multi-Criteria Lambda Sorting",
        "prompt": (
            "Complete `rank_products(products)` where `products` is a list of `(name, sales)` tuples. "
            "Sort first by `sales` **descending**, and break ties by `name` **ascending** (A→Z)."
        ),
        "template": (
            "def rank_products(products):\n"
            "    return sorted(products, key=___1___)\n"
        ),
        "blank_labels": {"1": "lambda expression returning sort key tuple"},
        "sample_blanks": {"1": "lambda p: (-p[1], p[0])"},
        "alt_blanks": {"1": "lambda item: (-item[1], item[0])"},
        "reference_code": (
            "def rank_products(products):\n"
            "    return sorted(products, key=lambda p: (-p[1], p[0]))\n"
        ),
        "hints": [
            "A lambda can return a tuple `(primary_key, secondary_key)` for multi-criteria sorting.",
            "Negate numeric `sales` (`-p[1]`) to sort descending while keeping `p[0]` ascending!",
            "Blank 1: `lambda p: (-p[1], p[0])`.",
        ],
        "explanation": "Returning `(-p[1], p[0])` from `key=` sorts descending on sales and ascending on product name for ties.",
        "evaluator_key": "eval_s2_lambda_sort",
    },
    {
        "id": "S2_T4_02",
        "section": 2,
        "topic": 4,
        "points": 5,
        "paper": "B",
        "source": "Labs",
        "title": "Flexible Checkout with *args & Default Parameter",
        "prompt": (
            "Complete `checkout_total(*prices, discount=0.0)` so it sums an arbitrary number of item prices "
            "and applies `discount` (e.g. `checkout_total(100, 200, 50, discount=0.1)` returns `315.0`)."
        ),
        "template": (
            "def checkout_total(___1___):\n"
            "    subtotal = ___2___\n"
            "    return subtotal * (1 - discount)\n"
        ),
        "blank_labels": {
            "1": "Parameter list (*args and keyword-only/default discount)",
            "2": "Sum all prices",
        },
        "sample_blanks": {"1": "*prices, discount=0.0", "2": "sum(prices)"},
        "reference_code": (
            "def checkout_total(*prices, discount=0.0):\n"
            "    subtotal = sum(prices)\n"
            "    return subtotal * (1 - discount)\n"
        ),
        "hints": [
            "Parameters after `*prices` can only be passed as keyword arguments (e.g. `discount=0.1`), which matches Topic 4 parameter ordering!",
            "`prices` is a tuple of all positional numbers passed in, so `sum(prices)` computes the subtotal.",
            "Blank 1: `*prices, discount=0.0`; Blank 2: `sum(prices)`.",
        ],
        "explanation": "`*prices` collects arbitrary positional prices into a tuple; `discount=0.0` provides a default keyword parameter.",
        "evaluator_key": "eval_s2_kwargs_discount",
    },

    # ---------- TOPIC 5 ----------
    {
        "id": "S2_T5_01",
        "section": 2,
        "topic": 5,
        "points": 5,
        "paper": "A",
        "source": "In-Class Exercises",
        "title": "Business Inventory Product Class",
        "prompt": (
            "Complete the `Product` class: `__init__` stores `name`, `price`, `stock`; "
            "`sell(qty)` reduces `self.stock` by `qty` and returns `True` if `qty <= self.stock`, otherwise returns `False` without changing stock."
        ),
        "template": (
            "class Product:\n"
            "    def __init__(___1___):\n"
            "        self.name = name\n"
            "        self.price = price\n"
            "        self.stock = stock\n"
            "\n"
            "    def sell(self, qty):\n"
            "        if ___2___:\n"
            "            ___3___\n"
            "            return True\n"
            "        return False\n"
        ),
        "blank_labels": {
            "1": "__init__ parameters",
            "2": "Condition checking sufficient stock",
            "3": "Decrement instance stock",
        },
        "sample_blanks": {
            "1": "self, name, price, stock",
            "2": "qty <= self.stock",
            "3": "self.stock -= qty",
        },
        "alt_blanks": {
            "1": "self, name, price, stock=0",
            "2": "self.stock >= qty",
            "3": "self.stock = self.stock - qty",
        },
        "reference_code": (
            "class Product:\n"
            "    def __init__(self, name, price, stock):\n"
            "        self.name = name\n"
            "        self.price = price\n"
            "        self.stock = stock\n\n"
            "    def sell(self, qty):\n"
            "        if qty <= self.stock:\n"
            "            self.stock -= qty\n"
            "            return True\n"
            "        return False\n"
        ),
        "hints": [
            "Every instance method (including `__init__`) must take `self` as its first parameter.",
            "Inside `sell(self, qty)`, always access `self.stock`, not bare `stock`.",
            "Blanks: `self, name, price, stock`, `qty <= self.stock`, `self.stock -= qty`.",
        ],
        "explanation": "`self` binds instance attributes (`self.stock`), allowing each `Product` object to track its own inventory.",
        "evaluator_key": "eval_s2_inventory_class",
    },
    {
        "id": "S2_T5_02",
        "section": 2,
        "topic": 5,
        "points": 5,
        "paper": "B",
        "source": "Original Business Scenario",
        "title": "BankAccount Class & Class Attributes",
        "prompt": (
            "Complete `BankAccount` with a class attribute `bank_name = \"HKUST Bank\"`, "
            "an `__init__` taking `(owner, balance=0)`, and `deposit(amount)` adding `amount` to `self.balance`."
        ),
        "template": (
            "class BankAccount:\n"
            "    ___1___\n"
            "\n"
            "    def __init__(self, owner, balance=0):\n"
            "        self.owner = owner\n"
            "        ___2___\n"
            "\n"
            "    def deposit(self, amount):\n"
            "        ___3___\n"
        ),
        "blank_labels": {
            "1": "Class attribute bank_name = 'HKUST Bank'",
            "2": "Store balance on self",
            "3": "Increase self.balance by amount",
        },
        "sample_blanks": {
            "1": "bank_name = 'HKUST Bank'",
            "2": "self.balance = balance",
            "3": "self.balance += amount",
        },
        "reference_code": (
            "class BankAccount:\n"
            "    bank_name = 'HKUST Bank'\n\n"
            "    def __init__(self, owner, balance=0):\n"
            "        self.owner = owner\n"
            "        self.balance = balance\n\n"
            "    def deposit(self, amount):\n"
            "        self.balance += amount\n"
        ),
        "hints": [
            "Class attributes are defined directly inside `class BankAccount:` outside methods.",
            "Instance attributes must be assigned to `self.<attr>` inside `__init__`.",
            "Blanks: `bank_name = 'HKUST Bank'`, `self.balance = balance`, `self.balance += amount`.",
        ],
        "explanation": "Class attributes belong to the class and are shared by instances; `self.balance` belongs to each instance.",
        "evaluator_key": "eval_s2_bank_account_class",
    },

    # ---------- TOPIC 6 ----------
    {
        "id": "S2_T6_01",
        "section": 2,
        "topic": 6,
        "points": 5,
        "paper": "A",
        "source": "Original Business Scenario",
        "title": "Scrape Product Titles & Prices (.find_all)",
        "prompt": (
            "Using the offline **TechHub HK Storefront** HTML (`response.content`), fill in the blanks to extract "
            "`titles` (list of strings) and `prices` (list of integers) for all 5 products."
        ),
        "fixture_key": "ecommerce",
        "template": (
            "soup = BeautifulSoup(response.content, 'html.parser')\n"
            "titles, prices = [], []\n"
            "for card in soup.find_all(___1___):\n"
            "    titles.append(card.find(___2___).get_text(strip=True))\n"
            "    prices.append(int(card.find(___3___).get_text(strip=True)))\n"
        ),
        "blank_labels": {
            "1": "find_all args for product card div",
            "2": "find args for product title heading/link",
            "3": "find args for current price span",
        },
        "sample_blanks": {
            "1": "'div', class_='product-card'",
            "2": "'h2', class_='product-title'",
            "3": "'span', class_='price-current'",
        },
        "alt_blanks": {
            "1": "'div', {'class': 'product-card'}",
            "2": "'a'",
            "3": "'span', {'data-currency': 'HKD'}",
        },
        "reference_code": (
            "soup = BeautifulSoup(response.content, 'html.parser')\n"
            "titles, prices = [], []\n"
            "for card in soup.find_all('div', class_='product-card'):\n"
            "    titles.append(card.find('h2', class_='product-title').get_text(strip=True))\n"
            "    prices.append(int(card.find('span', class_='price-current').get_text(strip=True)))\n"
        ),
        "hints": [
            "Open the HTML Inspector above to check the class names on each product card, title, and price.",
            "Each product is `<div class=\"product-card\" ...>`, title is `<h2 class=\"product-title\">`, current price is `<span class=\"price-current\">`.",
            "Blanks: `'div', class_='product-card'`, `'h2', class_='product-title'`, `'span', class_='price-current'`.",
        ],
        "explanation": "`.find_all('div', class_='product-card')` iterates each product card cleanly; `.get_text(strip=True)` removes whitespace.",
        "evaluator_key": "eval_s2_bs4_catalog",
    },
    {
        "id": "S2_T6_02",
        "section": 2,
        "topic": 6,
        "points": 5,
        "paper": "B",
        "source": "Original Business Scenario",
        "title": "Extract Attributes & Links (.select / .get)",
        "prompt": (
            "On the same **TechHub HK Storefront** HTML (`response.content`), fill in the blanks using CSS selectors "
            "to collect `skus` (`data-sku` attribute of each card) and `urls` (`href` attribute of each product link)."
        ),
        "fixture_key": "ecommerce",
        "template": (
            "soup = BeautifulSoup(response.content, 'html.parser')\n"
            "skus = [card.___1___ for card in soup.select(___2___)]\n"
            "urls = [a.___3___ for a in soup.select(___4___)]\n"
        ),
        "blank_labels": {
            "1": "Get 'data-sku' attribute from card",
            "2": "CSS selector for product cards",
            "3": "Get 'href' attribute from <a> tag",
            "4": "CSS selector for product title links",
        },
        "sample_blanks": {
            "1": "get('data-sku')",
            "2": "'div.product-card'",
            "3": "get('href')",
            "4": "'h2.product-title > a'",
        },
        "alt_blanks": {
            "1": "['data-sku']",
            "2": "'.product-card'",
            "3": "['href']",
            "4": "'.product-card a'",
        },
        "reference_code": (
            "soup = BeautifulSoup(response.content, 'html.parser')\n"
            "skus = [card.get('data-sku') for card in soup.select('div.product-card')]\n"
            "urls = [a.get('href') for a in soup.select('h2.product-title > a')]\n"
        ),
        "hints": [
            "In CSS selector syntax, class uses a leading dot: `div.product-card` or `.product-card`.",
            "Use `.get('data-sku')` and `.get('href')` on Tag objects.",
            "Blanks: `get('data-sku')`, `'div.product-card'`, `get('href')`, `'h2.product-title > a'`.",
        ],
        "explanation": "`.select()` takes CSS selectors and `.get(attr)` reads HTML tag attributes safely.",
        "evaluator_key": "eval_s2_bs4_select_links",
    },

    # ---------- TOPIC 7 ----------
    {
        "id": "S2_T7_01",
        "section": 2,
        "topic": 7,
        "points": 5,
        "paper": "A",
        "source": "In-Class Exercises",
        "title": "Pandas .query() Filtering (Students Dataset)",
        "prompt": (
            "Given DataFrame `students` (`student_id, name, major, year, gpa, credits`), use `.query()` to find:\n"
            "1) `finance_honors`: Finance majors with GPA > 3.5\n"
            "2) `eng_mid`: Engineering majors (major contains `'Engineering'`) with `2.5 <= gpa <= 3.5`"
        ),
        "dataset_key": "university_students",
        "template": (
            "finance_honors = students.query(___1___)\n"
            "eng_mid = students.query(___2___)\n"
        ),
        "blank_labels": {
            "1": "Query string for Finance & GPA > 3.5",
            "2": "Query string for Engineering & 2.5 <= GPA <= 3.5",
        },
        "sample_blanks": {
            "1": "\"major == 'Finance' and gpa > 3.5\"",
            "2": "\"major.str.contains('Engineering') and 2.5 <= gpa <= 3.5\"",
        },
        "alt_blanks": {
            "1": "'major == \"Finance\" and gpa > 3.5'",
            "2": "\"major.str.contains('Engineering') and gpa >= 2.5 and gpa <= 3.5\"",
        },
        "reference_code": (
            "finance_honors = students.query(\"major == 'Finance' and gpa > 3.5\")\n"
            "eng_mid = students.query(\"major.str.contains('Engineering') and 2.5 <= gpa <= 3.5\")\n"
        ),
        "hints": [
            "Inside `.query()`, combine conditions with `and` / `or` and wrap string literals in inner quotes.",
            "For substring matching in `.query()`, use `major.str.contains('Engineering')` (just like Topic 7 Revision!).",
            "Blank 1: `\"major == 'Finance' and gpa > 3.5\"`; Blank 2: `\"major.str.contains('Engineering') and 2.5 <= gpa <= 3.5\"`.",
        ],
        "explanation": "Pandas `.query()` supports `and`/`or`, chained inequalities `2.5 <= gpa <= 3.5`, and `.str.contains()`.",
        "evaluator_key": "eval_s2_pandas_query_students",
    },
    {
        "id": "S2_T7_02",
        "section": 2,
        "topic": 7,
        "points": 5,
        "paper": "B",
        "source": "In-Class Exercises",
        "title": "Pandas GroupBy & Sort (Olympic Medals)",
        "prompt": (
            "Given `medals` (`year, country, total, type, city`), compute `country_totals`: "
            "total medals won by each `country`, sorted from highest to lowest."
        ),
        "dataset_key": "medals",
        "template": (
            "country_totals = medals.groupby(___1___)[___2___].sum().sort_values(___3___)\n"
        ),
        "blank_labels": {
            "1": "Grouping column",
            "2": "Numeric column to sum",
            "3": "Sort descending argument",
        },
        "sample_blanks": {
            "1": "'country'",
            "2": "'total'",
            "3": "ascending=False",
        },
        "reference_code": (
            "country_totals = medals.groupby('country')['total'].sum().sort_values(ascending=False)\n"
        ),
        "hints": [
            "Split by `'country'`, select `'total'`, apply `.sum()`.",
            "On a Series, `.sort_values(ascending=False)` sorts descending without needing `by=`.",
            "Blanks: `'country'`, `'total'`, `ascending=False`.",
        ],
        "explanation": "Split-apply-combine: `.groupby('country')['total'].sum()` then `.sort_values(ascending=False)`.",
        "evaluator_key": "eval_s2_pandas_medals_groupby",
    },

    # ---------- TOPIC 8 ----------
    {
        "id": "S2_T8_01",
        "section": 2,
        "topic": 8,
        "points": 5,
        "paper": "B",
        "source": "Original Business Scenario",
        "title": "Streamlit Session State Click Counter",
        "prompt": (
            "Complete this Streamlit app snippet so `st.session_state['count']` initializes to `0` if absent, "
            "increments by `1` whenever the `\"Add Visit\"` button is clicked, and displays the count with `st.write()`."
        ),
        "template": (
            "if ___1___ not in st.session_state:\n"
            "    st.session_state['count'] = 0\n"
            "\n"
            "if st.button(___2___):\n"
            "    ___3___\n"
            "\n"
            "st.write(f\"Visits: {st.session_state['count']}\")\n"
        ),
        "blank_labels": {
            "1": "Key name string to check in session_state",
            "2": "Button label",
            "3": "Increment session_state['count']",
        },
        "sample_blanks": {
            "1": "'count'",
            "2": "'Add Visit'",
            "3": "st.session_state['count'] += 1",
        },
        "alt_blanks": {
            "1": "\"count\"",
            "2": "\"Add Visit\"",
            "3": "st.session_state.count += 1",
        },
        "reference_code": (
            "if 'count' not in st.session_state:\n"
            "    st.session_state['count'] = 0\n\n"
            "if st.button('Add Visit'):\n"
            "    st.session_state['count'] += 1\n\n"
            "st.write(f\"Visits: {st.session_state['count']}\")\n"
        ),
        "hints": [
            "Check `'count' not in st.session_state` before initializing it to `0` so reruns don't reset it.",
            "When `st.button('Add Visit')` returns `True`, add 1 to `st.session_state['count']`.",
            "Blanks: `'count'`, `'Add Visit'`, `st.session_state['count'] += 1`.",
        ],
        "explanation": "`st.session_state` preserves values across Streamlit's top-to-bottom reruns.",
        "evaluator_key": "eval_s2_streamlit_session_state",
    },
]


SECTION3_QUESTIONS: list[dict] = [
    # ---------- PAPER A: OFFICIAL EXAM SAMPLES & FINAL REVIEW ----------
    {
        "id": "S3_CRITIC_REVIEWS",
        "section": 3,
        "topic": 6,
        "points": 10,
        "paper": "A",
        "source": "Final Preparation",
        "title": "TV Series Critic Reviews Web Scraper (Exam Sample Q1)",
        "fixture_key": "critic_reviews",
        "prompt": (
            "Scrape all critic reviews from the offline TV series review page (`response.content`).\n\n"
            "Each review row is a `<div class=\"row review_table_row\" data-qa=\"review-item\">` containing:\n"
            "- Critic name (`<a ... class=\"bold articleLink critic__name\" data-qa=\"review-critic-link\">`)\n"
            "- Publication date (`<div class=\"critic__review-date subtle small\" data-qa=\"review-date\">`)\n"
            "- Quote (`<div class=\"critic__review-quote\" data-qa=\"review-quote\">`)\n"
            "- Full review link (`<div class=\"small subtle\"><a href=\"...\">Full Review</a>...</div>`)\n\n"
            "Populate lists `critic_name`, `review_date`, `review_quote`, and `review_link`."
        ),
        "template": (
            "reviews_soup = BeautifulSoup(response.content, 'html.parser')\n"
            "critic_name = []; review_date = []; review_quote = []; review_link = []\n"
            "\n"
            "for row in reviews_soup.find_all(___1___):\n"
            "    name = row.select_one(___2___).get_text(strip=True)\n"
            "    critic_name.append(name)\n"
            "    date = row.find(___3___).get_text(strip=True)\n"
            "    review_date.append(date)\n"
            "    quote = row.find(___4___).get_text(strip=True)\n"
            "    review_quote.append(quote)\n"
            "    link = row.select_one(___5___).___6___\n"
            "    review_link.append(link)\n"
        ),
        "blank_labels": {
            "1": "find_all args for each review row div",
            "2": "CSS selector for critic name link",
            "3": "find args for review date div",
            "4": "find args for review quote div",
            "5": "CSS selector for the 'Full Review' <a> tag (careful: rows have 3 <a> tags!)",
            "6": "Extract 'href' attribute (e.g. get('href'))",
        },
        "sample_blanks": {
            "1": "'div', class_='review_table_row'",
            "2": "'a.critic__name'",
            "3": "'div', class_='critic__review-date'",
            "4": "'div', class_='critic__review-quote'",
            "5": "'div.small.subtle > a'",
            "6": "get('href')",
        },
        "alt_blanks": {
            "1": "'div', {'data-qa': 'review-item'}",
            "2": "'a[data-qa=\"review-critic-link\"]'",
            "3": "'div', {'data-qa': 'review-date'}",
            "4": "'div', {'data-qa': 'review-quote'}",
            "5": "'div.review_desc div.small a'",
            "6": "attrs['href']",
        },
        "scratch_starter": (
            "# Available: BeautifulSoup, response (offline MockResponse with .content)\n"
            "reviews_soup = BeautifulSoup(response.content, 'html.parser')\n"
            "critic_name = []\n"
            "review_date = []\n"
            "review_quote = []\n"
            "review_link = []\n\n"
            "# Write your scraping loop below:\n"
        ),
        "reference_code": (
            "reviews_soup = BeautifulSoup(response.content, 'html.parser')\n"
            "critic_name = []; review_date = []; review_quote = []; review_link = []\n\n"
            "for row in reviews_soup.find_all('div', class_='review_table_row'):\n"
            "    name = row.select_one('a.critic__name').get_text(strip=True)\n"
            "    critic_name.append(name)\n"
            "    date = row.find('div', class_='critic__review-date').get_text(strip=True)\n"
            "    review_date.append(date)\n"
            "    quote = row.find('div', class_='critic__review-quote').get_text(strip=True)\n"
            "    review_quote.append(quote)\n"
            "    link = row.select_one('div.small.subtle > a').get('href')\n"
            "    review_link.append(link)\n"
        ),
        "hints": [
            "Open the **HTML Inspector** below to see the exact tags/classes. Watch out: each row has THREE `<a>` tags (critic name, publication, and Full Review)!",
            "Use `row.select_one('div.small.subtle > a')` or `'div.review_desc a'` so you don't accidentally grab the critic profile URL.",
            "Blanks: `'div', class_='review_table_row'`, `'a.critic__name'`, `'div', class_='critic__review-date'`, `'div', class_='critic__review-quote'`, `'div.small.subtle > a'`, `get('href')`.",
        ],
        "explanation": "Notice how `.find_all('div', class_='review_table_row')` isolates each row, and `'div.small.subtle > a'` disambiguates the Full Review link from the other two `<a>` tags.",
        "evaluator_key": "eval_s3_critic_reviews",
    },
    {
        "id": "S3_PENGUINS_APP",
        "section": 3,
        "topic": 8,
        "points": 10,
        "paper": "A",
        "source": "Final Preparation",
        "title": "Streamlit Penguins Interactive Dashboard (Exam Sample Q2)",
        "dataset_key": "penguins",
        "prompt": (
            "Complete the Streamlit dashboard using `penguins_df` and `st`:\n"
            "- **Species Filter (`st.selectbox`)**: options `['All', 'Adelie', 'Gentoo', 'Chinstrap']`\n"
            "- **Bill Length Range (`st.slider`)**: range `30` to `60` mm, default `(30, 60)`\n"
            "- **Filter `filtered_df`** using `.query()` based on `species` (when `!= 'All'`) and `bill_range`\n"
            "- **Bar Chart (`st.bar_chart`)**: show `bill_length_mm` (`y`) by `species` (`x`) for `filtered_df`."
        ),
        "template": (
            "species = st.selectbox(___1___)\n"
            "bill_range = st.slider(___2___)\n"
            "\n"
            "# Filter data based on widgets\n"
            "filtered_df = penguins_df.copy()\n"
            "if species != 'All':\n"
            "    filtered_df = filtered_df.query(___3___)\n"
            "\n"
            "filtered_df = filtered_df.query(___4___)\n"
            "\n"
            "# Plot bar chart\n"
            "st.bar_chart(___5___)\n"
        ),
        "blank_labels": {
            "1": "selectbox args (label and options list)",
            "2": "slider args (label, min=30, max=60, value=(30, 60))",
            "3": "query string filtering species",
            "4": "query string filtering bill_length_mm within bill_range",
            "5": "bar_chart args (filtered_df, x='species', y='bill_length_mm')",
        },
        "sample_blanks": {
            "1": "\"Select Species\", ['All', 'Adelie', 'Gentoo', 'Chinstrap']",
            "2": "\"Select Bill Length Range (mm)\", min_value=30, max_value=60, value=(30, 60)",
            "3": "f\"species == '{species}'\"",
            "4": "f\"bill_length_mm >= {bill_range[0]} and bill_length_mm <= {bill_range[1]}\"",
            "5": "filtered_df, x='species', y='bill_length_mm'",
        },
        "alt_blanks": {
            "1": "\"Species\", options=['All', 'Adelie', 'Gentoo', 'Chinstrap']",
            "2": "\"Bill Length\", 30, 60, (30, 60)",
            "3": "\"species == @species\"",
            "4": "f\"{bill_range[0]} <= bill_length_mm <= {bill_range[1]}\"",
            "5": "data=filtered_df, x='species', y='bill_length_mm'",
        },
        "scratch_starter": (
            "# Available: st (Streamlit), penguins_df (DataFrame)\n"
            "# Create selectbox, slider, filter into `filtered_df`, and plot st.bar_chart\n"
        ),
        "reference_code": (
            "species = st.selectbox(\"Select Species\", ['All', 'Adelie', 'Gentoo', 'Chinstrap'])\n"
            "bill_range = st.slider(\"Select Bill Length Range (mm)\", min_value=30, max_value=60, value=(30, 60))\n\n"
            "filtered_df = penguins_df.copy()\n"
            "if species != 'All':\n"
            "    filtered_df = filtered_df.query(f\"species == '{species}'\")\n\n"
            "filtered_df = filtered_df.query(f\"bill_length_mm >= {bill_range[0]} and bill_length_mm <= {bill_range[1]}\")\n"
            "st.bar_chart(filtered_df, x='species', y='bill_length_mm')\n"
        ),
        "hints": [
            "Passing a tuple `(30, 60)` as the default `value=` turns `st.slider` into a two-ended range slider.",
            "In `.query()`, use `f\"species == '{species}'\"` (or `\"species == @species\"`) and `f\"{bill_range[0]} <= bill_length_mm <= {bill_range[1]}\"`.",
            "For the chart: `st.bar_chart(filtered_df, x='species', y='bill_length_mm')`.",
        ],
        "explanation": "Range sliders return a 2-tuple `(low, high)`, which feeds directly into `.query()` before plotting `st.bar_chart(filtered_df, x='species', y='bill_length_mm')`.",
        "evaluator_key": "eval_s3_penguins_dashboard",
    },
    {
        "id": "S3_FESTIVAL_WINNER",
        "section": 3,
        "topic": 3,
        "points": 10,
        "paper": "A",
        "source": "Final Preparation",
        "title": "HK Film Festival Popularity Award (2D List Aggregation)",
        "prompt": (
            "Adapted from `Final Preparation` Q5: Survey ratings are stored in a 2D list `forms`, where each inner list "
            "contains ratings from one respondent for `N` nominated movies (assume non-empty, equal length, no ties).\n\n"
            "Complete `get_winning_movie(forms)` to return `(winning_movie_number, highest_avg)` where "
            "`winning_movie_number` is **1-based** (`1` for index `0`, `2` for index `1`, etc.) and `highest_avg` is its average rating."
        ),
        "template": (
            "def get_winning_movie(forms):\n"
            "    num_movies = len(forms[0])\n"
            "    avgs = []\n"
            "    for j in range(num_movies):\n"
            "        col_sum = ___1___\n"
            "        avgs.append(___2___)\n"
            "    best_idx = ___3___\n"
            "    return (best_idx + 1, avgs[best_idx])\n"
        ),
        "blank_labels": {
            "1": "Sum ratings for movie column j across all respondents",
            "2": "Average rating for movie j",
            "3": "0-based index of the maximum average in avgs",
        },
        "sample_blanks": {
            "1": "sum(row[j] for row in forms)",
            "2": "col_sum / len(forms)",
            "3": "avgs.index(max(avgs))",
        },
        "alt_blanks": {
            "1": "sum(forms[i][j] for i in range(len(forms)))",
            "2": "col_sum / len(forms)",
            "3": "max(range(num_movies), key=lambda k: avgs[k])",
        },
        "scratch_starter": (
            "def get_winning_movie(forms):\n"
            "    # Return (1_based_movie_number, highest_average)\n"
            "    pass\n"
        ),
        "reference_code": (
            "def get_winning_movie(forms):\n"
            "    num_movies = len(forms[0])\n"
            "    avgs = []\n"
            "    for j in range(num_movies):\n"
            "        col_sum = sum(row[j] for row in forms)\n"
            "        avgs.append(col_sum / len(forms))\n"
            "    best_idx = avgs.index(max(avgs))\n"
            "    return (best_idx + 1, avgs[best_idx])\n"
        ),
        "hints": [
            "Remember: each row is a respondent and each column `j` is a movie!",
            "Compute each column's average by summing `row[j]` for every `row` in `forms` and dividing by `len(forms)`.",
            "Find the winning index using `avgs.index(max(avgs))` and add `1` for 1-based movie numbering.",
        ],
        "explanation": "Column-wise aggregation over a 2D list computes each movie's average across respondents; `.index(max(avgs))` finds the winner.",
        "evaluator_key": "eval_s3_festival_winner",
    },

    # ---------- PAPER B: LABS & APPLIED BUSINESS SCENARIOS ----------
    {
        "id": "S3_ISOM_EXAMS",
        "section": 3,
        "topic": 6,
        "points": 10,
        "paper": "B",
        "source": "Labs",
        "title": "HKUST ISOM Exam Schedule Scraper (Lab 10)",
        "fixture_key": "isom_exams",
        "prompt": (
            "Scrape the offline HKUST ISOM exam schedule (`response.content`) into a Pandas DataFrame `exam_df` with columns:\n"
            "`['Course Code', 'Course Team', 'Exam Date', 'Exam Start Time', 'Exam End Time', 'Exam Venue']`.\n\n"
            "Rules:\n"
            "1. Only include **UG courses** (4-digit number `< 5000`).\n"
            "2. Skip courses with **no exam** (`td.date` text equals `'-'`).\n"
            "3. `Course Team` is `'IS'` if number `< X500` (e.g. `1400`, `3400` -> `int(num) % 1000 < 500`), else `'OM'`.\n"
            "4. Join multiple `<br>`-separated venues with `'; '` (`get_text('; ', strip=True)`)."
        ),
        "template": (
            "soup = BeautifulSoup(response.content, 'html.parser')\n"
            "rows = []\n"
            "for course in soup.select(___1___):\n"
            "    code = course.select_one('div.subject').get_text(strip=True).split(' - ')[0]\n"
            "    num = int(code.split()[1])\n"
            "    date = course.select_one('td.date').get_text(strip=True)\n"
            "    if ___2___:\n"
            "        continue\n"
            "    team = ___3___\n"
            "    start_t, end_t = course.select_one('td.time').get_text(strip=True).split(___4___)\n"
            "    venue = course.select_one('td.venue').___5___\n"
            "    rows.append({'Course Code': code, 'Course Team': team, 'Exam Date': date,\n"
            "                 'Exam Start Time': start_t, 'Exam End Time': end_t, 'Exam Venue': venue})\n"
            "exam_df = pd.DataFrame(rows)\n"
        ),
        "blank_labels": {
            "1": "CSS selector for each course block",
            "2": "Skip PG courses (>=5000) or courses with no exam (date == '-')",
            "3": "Conditional expression for 'IS' vs 'OM'",
            "4": "Separator inside td.time",
            "5": "get_text call joining <br> venues with '; '",
        },
        "sample_blanks": {
            "1": "'div.course'",
            "2": "num >= 5000 or date == '-'",
            "3": "'IS' if num % 1000 < 500 else 'OM'",
            "4": "' - '",
            "5": "get_text('; ', strip=True)",
        },
        "scratch_starter": (
            "# Available: BeautifulSoup, pd, response (offline ISOM_EXAMS_HTML)\n"
            "# Build DataFrame `exam_df` with columns:\n"
            "# ['Course Code', 'Course Team', 'Exam Date', 'Exam Start Time', 'Exam End Time', 'Exam Venue']\n"
        ),
        "reference_code": (
            "soup = BeautifulSoup(response.content, 'html.parser')\n"
            "rows = []\n"
            "for course in soup.select('div.course'):\n"
            "    code = course.select_one('div.subject').get_text(strip=True).split(' - ')[0]\n"
            "    num = int(code.split()[1])\n"
            "    date = course.select_one('td.date').get_text(strip=True)\n"
            "    if num >= 5000 or date == '-':\n"
            "        continue\n"
            "    team = 'IS' if num % 1000 < 500 else 'OM'\n"
            "    start_t, end_t = course.select_one('td.time').get_text(strip=True).split(' - ')\n"
            "    venue = course.select_one('td.venue').get_text('; ', strip=True)\n"
            "    rows.append({'Course Code': code, 'Course Team': team, 'Exam Date': date,\n"
            "                 'Exam Start Time': start_t, 'Exam End Time': end_t, 'Exam Venue': venue})\n"
            "exam_df = pd.DataFrame(rows)\n"
        ),
        "hints": [
            "Inspect the ISOM HTML above: each course is in `<div class=\"course\">`, and `ISOM 5020` is PG while `ISOM 3330` has `date == '-'`.",
            "Remember `num % 1000 < 500` distinguishes `X000-X499` (IS) from `X500-X999` (OM), and `.get_text('; ', strip=True)` joins `<br>` venues!",
            "Blanks: `'div.course'`, `num >= 5000 or date == '-'`, `'IS' if num % 1000 < 500 else 'OM'`, `' - '`, `get_text('; ', strip=True)`.",
        ],
        "explanation": "Combines BeautifulSoup CSS selectors, edge-case filtering (`num >= 5000`, `date == '-'`), `get_text('; ', strip=True)` for `<br>`, and DataFrame construction.",
        "evaluator_key": "eval_s3_isom_exams",
    },
    {
        "id": "S3_RETAIL_PANDAS",
        "section": 3,
        "topic": 7,
        "points": 10,
        "paper": "B",
        "source": "Original Business Scenario",
        "title": "HK Retail E-Commerce Revenue Analytics (Pandas)",
        "dataset_key": "retail_orders",
        "prompt": (
            "Given DataFrame `orders` (`order_id, order_date, region, category, product, unit_price, quantity, discount_pct, customer_tier`):\n"
            "1. Create column `net_revenue` = `unit_price * quantity * (1 - discount_pct / 100)`.\n"
            "2. Create `gold_orders` containing only `'Gold'` `customer_tier` rows using `.query()`.\n"
            "3. Compute `region_revenue`: total `net_revenue` per `region` (from `gold_orders`), sorted descending.\n"
            "4. Store the highest-revenue Gold region name in `top_region`."
        ),
        "template": (
            "orders['net_revenue'] = ___1___\n"
            "gold_orders = orders.query(___2___)\n"
            "region_revenue = gold_orders.groupby(___3___)[___4___].sum().sort_values(ascending=False)\n"
            "top_region = ___5___\n"
        ),
        "blank_labels": {
            "1": "Vectorized net_revenue formula",
            "2": "Query string for customer_tier == 'Gold'",
            "3": "Grouping column",
            "4": "Column to aggregate",
            "5": "Top region name from region_revenue",
        },
        "sample_blanks": {
            "1": "orders['unit_price'] * orders['quantity'] * (1 - orders['discount_pct'] / 100)",
            "2": "\"customer_tier == 'Gold'\"",
            "3": "'region'",
            "4": "'net_revenue'",
            "5": "region_revenue.index[0]",
        },
        "scratch_starter": (
            "# Available: pd, orders (DataFrame)\n"
            "# Compute: orders['net_revenue'], gold_orders, region_revenue, top_region\n"
        ),
        "reference_code": (
            "orders['net_revenue'] = orders['unit_price'] * orders['quantity'] * (1 - orders['discount_pct'] / 100)\n"
            "gold_orders = orders.query(\"customer_tier == 'Gold'\")\n"
            "region_revenue = gold_orders.groupby('region')['net_revenue'].sum().sort_values(ascending=False)\n"
            "top_region = region_revenue.index[0]\n"
        ),
        "hints": [
            "Pandas arithmetic works column-wise: `orders['unit_price'] * orders['quantity'] * (1 - orders['discount_pct'] / 100)`.",
            "After `.groupby('region')['net_revenue'].sum().sort_values(ascending=False)`, the top region name is `.index[0]`.",
            "Blanks: vectorized formula, `\"customer_tier == 'Gold'\"`, `'region'`, `'net_revenue'`, `region_revenue.index[0]`.",
        ],
        "explanation": "Uses vectorized Pandas column arithmetic, `.query()` filtering, `.groupby().sum()`, `.sort_values()`, and `.index[0]`.",
        "evaluator_key": "eval_s3_retail_pandas",
    },
    {
        "id": "S3_STOCK_DASHBOARD",
        "section": 3,
        "topic": 8,
        "points": 10,
        "paper": "B",
        "source": "In-Class Exercises",
        "title": "Interactive Stock Price Dashboard (Topic 8)",
        "dataset_key": "stocks",
        "prompt": (
            "Complete the Streamlit stock comparison app using `stocks` (`symbol, date, price` from 2000–2010):\n"
            "- Inside `with st.sidebar:`: create `symbols = st.multiselect(...)`, `active = st.checkbox('Show all years', value=True)`, and `year = st.slider(..., min_value=2000, max_value=2010, disabled=active)`.\n"
            "- Filter into `chart_data`: if `active` is True, filter `symbol in @symbols`; otherwise filter both `year` (`date >= f'{year}-01-01' and date < f'{year+1}-01-01'`) and `symbol in @symbols`.\n"
            "- Display `st.line_chart(chart_data, x='date', y='price', color='symbol')`."
        ),
        "template": (
            "available = ['AAPL', 'AMZN', 'GOOG', 'IBM', 'MSFT']\n"
            "with st.sidebar:\n"
            "    symbols = st.multiselect('Select stocks', options=available, default=['AAPL', 'AMZN'])\n"
            "    active = st.checkbox('Show all years', value=True)\n"
            "    year = st.slider('Select year', min_value=2000, max_value=2010, disabled=___1___)\n"
            "\n"
            "if not active:\n"
            "    chart_data = stocks.query(___2___)\n"
            "else:\n"
            "    chart_data = stocks.query(___3___)\n"
            "\n"
            "st.line_chart(___4___)\n"
        ),
        "blank_labels": {
            "1": "Disable slider when active is True",
            "2": "Query string filtering year and symbols",
            "3": "Query string filtering symbols only",
            "4": "st.line_chart arguments",
        },
        "sample_blanks": {
            "1": "active",
            "2": "f\"date < {year + 1} and date >= {year} and symbol in {symbols}\"",
            "3": "f\"symbol in {symbols}\"",
            "4": "chart_data, x='date', y='price', color='symbol'",
        },
        "alt_blanks": {
            "1": "active",
            "2": "f\"date >= '{year}-01-01' and date < '{year + 1}-01-01' and symbol in @symbols\"",
            "3": "\"symbol in @symbols\"",
            "4": "data=chart_data, x='date', y='price', color='symbol'",
        },
        "scratch_starter": (
            "# Available: st (Streamlit), stocks (DataFrame with columns symbol, date, price)\n"
            "# Build sidebar multiselect, checkbox, slider, filter into `chart_data`, and call st.line_chart\n"
        ),
        "reference_code": (
            "available = ['AAPL', 'AMZN', 'GOOG', 'IBM', 'MSFT']\n"
            "with st.sidebar:\n"
            "    symbols = st.multiselect('Select stocks', options=available, default=['AAPL', 'AMZN'])\n"
            "    active = st.checkbox('Show all years', value=True)\n"
            "    year = st.slider('Select year', min_value=2000, max_value=2010, disabled=active)\n\n"
            "if not active:\n"
            "    chart_data = stocks.query(f\"date < {year + 1} and date >= {year} and symbol in {symbols}\")\n"
            "else:\n"
            "    chart_data = stocks.query(f\"symbol in {symbols}\")\n\n"
            "st.line_chart(chart_data, x='date', y='price', color='symbol')\n"
        ),
        "hints": [
            "Look at `Topic 8.py`: `disabled=active` disables the year slider whenever 'Show all years' is checked.",
            "In `.query()`, `symbol in @symbols` (or `symbol in {symbols}`) filters multiple tickers cleanly.",
            "Blanks: `active`, `f\"date < {year + 1} and date >= {year} and symbol in {symbols}\"`, `f\"symbol in {symbols}\"`, `chart_data, x='date', y='price', color='symbol'`.",
        ],
        "explanation": "Combines `st.sidebar` layout, dynamic widget `disabled=active`, conditional Pandas `.query()`, and `st.line_chart` with `color='symbol'`.",
        "evaluator_key": "eval_s3_stock_dashboard",
    },
]
