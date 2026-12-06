"""Official ISOM 3400 Final Exam Review Guide Topics 1-8 metadata."""

TOPICS = {
    1: {
        "name": "Python Basics",
        "short": "T1: Basics",
        "guide_points": [
            "Arithmetic, comparison, and logical operators",
            "Built-in types (str, int, float, bool, list, tuple, dict) and conversions",
            "Variables, compound assignments (+=, -=), naming rules",
            "Strings: escape sequences, indexing/slicing [i:j], .split(), len()",
            "f-strings with format specifiers: f'{val:.2f}', alignment",
        ],
    },
    2: {
        "name": "Data Structures",
        "short": "T2: Data Structures",
        "guide_points": [
            "Lists & tuples: slicing, +, *, in, len/max/min/sum, index(), count()",
            "List mutability: item assignment, .sort() vs sorted(), .pop(), .append()",
            "Sequence unpacking with * operator; list & dict comprehensions",
            "Dictionaries: unique immutable keys, .get(), .keys(), .values(), .items(), dict()",
        ],
    },
    3: {
        "name": "Control Structures",
        "short": "T3: Control Flow",
        "guide_points": [
            "if / elif / else, nested if, conditional expressions (a if cond else b)",
            "while and for loops, break and continue",
            "range(), enumerate(seq, start=...), zip() for parallel traversals",
            "try / except / else / finally; NameError, TypeError, ValueError, IndexError, KeyError, AttributeError, ZeroDivisionError",
        ],
    },
    4: {
        "name": "Functions",
        "short": "T4: Functions",
        "guide_points": [
            "def, return (and implicit None), positional & keyword arguments",
            "Default parameter values, *args, **kwargs, parameter ordering",
            "Unpacking * and ** in function calls",
            "lambda expressions and sorting with key=lambda ...",
        ],
    },
    5: {
        "name": "Classes and Modules",
        "short": "T5: Classes & Modules",
        "guide_points": [
            "class definition, instantiation, __init__(self, ...)",
            "Regular methods, meaning of self",
            "Class attributes vs instance attributes; data vs function attributes",
            "Modules: import mod, from mod import name",
        ],
    },
    6: {
        "name": "Web Scraping (BeautifulSoup)",
        "short": "T6: Web Scraping",
        "guide_points": [
            "HTML tags (<h1>, <p>, <div>, <a>, <br>, <img>) and attributes (id, class)",
            "requests.get(url), response.content, BeautifulSoup(html, 'html.parser')",
            ".contents, .get_text(separator, strip=True), .get('href')",
            ".find() & .find_all(tag, attrs_dict) vs .select() & .select_one() CSS selectors (child >, descendant space)",
        ],
    },
    7: {
        "name": "Pandas",
        "short": "T7: Pandas",
        "guide_points": [
            ".loc (label-based, inclusive slice end) vs .iloc (position-based, exclusive slice end)",
            ".query() query strings, @variable references, string methods",
            "Split-apply-combine: .groupby(), .mean(), .max(), .min(), .first(), .nth()",
            "Sorting DataFrames with .sort_values(by=..., ascending=...)",
        ],
    },
    8: {
        "name": "Web App Development with Streamlit",
        "short": "T8: Streamlit",
        "guide_points": [
            "Text: st.write(), st.markdown()",
            "Charts: line_chart(), area_chart(), scatter_chart(), bar_chart() & when each fits",
            "Widgets: selectbox, radio, text_input, text_area, multiselect, slider, number_input, checkbox, toggle, button",
            "Widget keys, st.session_state persistence across reruns",
            "Layouts: st.sidebar, st.columns, st.container (dot notation vs with block)",
        ],
    },
}

SOURCES = [
    "Final Preparation",
    "Revision Questions",
    "In-Class Exercises",
    "Labs",
    "Assignments",
    "Original Business Scenario",
]
