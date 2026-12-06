"""Safe Python execution sandbox, blank splicer, and MockSt engine for ISOM 3400."""
from __future__ import annotations

import ast
import builtins
import contextlib
import copy
import ctypes
import io
import math
import re
import threading
import traceback
from dataclasses import dataclass, field
from typing import Any, Callable

import bs4
from bs4 import BeautifulSoup
import pandas as pd


FORBIDDEN_ATTRS = {"system", "popen", "rmtree", "remove", "unlink", "rmdir"}
FORBIDDEN_NAMES = {"eval", "exec", "__import__", "compile", "open", "exit", "quit"}


class MockResponse:
    """Offline HTTP response object mimicking requests.Response."""

    def __init__(self, html: str, status_code: int = 200, url: str = "https://offline.local"):
        self.text = html
        self.content = html.encode("utf-8")
        self.status_code = status_code
        self.url = url


class SessionDict(dict):
    """Mimics Streamlit's st.session_state supporting both key and attribute access."""

    def __getattr__(self, name: str) -> Any:
        try:
            return self[name]
        except KeyError as exc:
            raise AttributeError(name) from exc

    def __setattr__(self, name: str, value: Any) -> None:
        self[name] = value

    def __delattr__(self, name: str) -> None:
        try:
            del self[name]
        except KeyError as exc:
            raise AttributeError(name) from exc


class MockContainer:
    """Proxy for st.sidebar, st.columns()[i], st.container(), st.expander(), st.form()."""

    def __init__(self, root: "MockSt", name: str = "container"):
        self._root = root
        self._name = name

    def __enter__(self) -> "MockContainer":
        self._root._scope_stack.append(self._name)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if self._root._scope_stack:
            self._root._scope_stack.pop()

    def __getattr__(self, item: str) -> Any:
        attr = getattr(self._root, item)
        if callable(attr):
            def wrapped(*args, **kwargs):
                self._root._scope_stack.append(self._name)
                try:
                    return attr(*args, **kwargs)
                finally:
                    if self._root._scope_stack:
                        self._root._scope_stack.pop()
            return wrapped
        return attr


class MockSt:
    """Mock Streamlit runtime for functional grading of Topic 8 code."""

    def __init__(self, widget_overrides: dict[str, Any] | None = None, initial_session_state: dict[str, Any] | None = None):
        self.widget_overrides = widget_overrides or {}
        self.session_state = SessionDict(initial_session_state or {})
        self.widget_calls: list[dict[str, Any]] = []
        self.chart_calls: list[dict[str, Any]] = []
        self.output_calls: list[dict[str, Any]] = []
        self.layout_calls: list[dict[str, Any]] = []
        self._scope_stack: list[str] = []
        self.sidebar = MockContainer(self, "sidebar")

    def _current_scope(self) -> str:
        return "/".join(self._scope_stack) if self._scope_stack else "main"

    def _resolve_widget_value(self, kind: str, label: str, key: str | None, default_val: Any) -> Any:
        idx = sum(1 for c in self.widget_calls if c["kind"] == kind)
        candidates = [
            key if key else None,
            f"{kind}:{label}",
            f"{kind}#{idx}",
            kind,
            label,
        ]
        for cand in candidates:
            if cand and cand in self.widget_overrides:
                val = self.widget_overrides[cand]
                if key:
                    self.session_state[key] = val
                return val
        if key and key in self.session_state:
            return self.session_state[key]
        if key:
            self.session_state[key] = default_val
        return default_val

    def _record_widget(self, kind: str, label: str, value: Any, **meta: Any) -> Any:
        self.widget_calls.append({
            "kind": kind,
            "label": label,
            "value": value,
            "scope": self._current_scope(),
            **meta,
        })
        return value

    def set_page_config(self, *args, **kwargs) -> None:
        self.output_calls.append({"kind": "set_page_config", "args": args, "kwargs": kwargs})

    def title(self, body: Any, *args, **kwargs) -> None:
        self.output_calls.append({"kind": "title", "body": str(body), "scope": self._current_scope()})

    def header(self, body: Any, *args, **kwargs) -> None:
        self.output_calls.append({"kind": "header", "body": str(body), "scope": self._current_scope()})

    def subheader(self, body: Any, *args, **kwargs) -> None:
        self.output_calls.append({"kind": "subheader", "body": str(body), "scope": self._current_scope()})

    def markdown(self, body: Any, *args, **kwargs) -> None:
        self.output_calls.append({"kind": "markdown", "body": str(body), "scope": self._current_scope(), "kwargs": kwargs})

    def write(self, *args, **kwargs) -> None:
        self.output_calls.append({"kind": "write", "args": args, "scope": self._current_scope()})

    def dataframe(self, data: Any, *args, **kwargs) -> None:
        self.output_calls.append({"kind": "dataframe", "data": data, "scope": self._current_scope()})

    def table(self, data: Any, *args, **kwargs) -> None:
        self.output_calls.append({"kind": "table", "data": data, "scope": self._current_scope()})

    def info(self, body: Any, *args, **kwargs) -> None:
        self.output_calls.append({"kind": "info", "body": str(body), "scope": self._current_scope()})

    def warning(self, body: Any, *args, **kwargs) -> None:
        self.output_calls.append({"kind": "warning", "body": str(body), "scope": self._current_scope()})

    def error(self, body: Any, *args, **kwargs) -> None:
        self.output_calls.append({"kind": "error", "body": str(body), "scope": self._current_scope()})

    def success(self, body: Any, *args, **kwargs) -> None:
        self.output_calls.append({"kind": "success", "body": str(body), "scope": self._current_scope()})

    def divider(self) -> None:
        self.output_calls.append({"kind": "divider", "scope": self._current_scope()})

    def video(self, data: Any, *args, **kwargs) -> None:
        self.output_calls.append({"kind": "video", "data": data, "scope": self._current_scope()})

    def selectbox(self, label: str, options: Any = (), index: int = 0, key: str | None = None, **kwargs) -> Any:
        opts = list(options)
        default_val = opts[index] if opts and 0 <= index < len(opts) else (opts[0] if opts else None)
        val = self._resolve_widget_value("selectbox", label, key, default_val)
        return self._record_widget("selectbox", label, val, options=opts, index=index, key=key)

    def radio(self, label: str, options: Any = (), index: int = 0, key: str | None = None, **kwargs) -> Any:
        opts = list(options)
        default_val = opts[index] if opts and 0 <= index < len(opts) else (opts[0] if opts else None)
        val = self._resolve_widget_value("radio", label, key, default_val)
        return self._record_widget("radio", label, val, options=opts, index=index, key=key)

    def multiselect(self, label: str, options: Any = (), default: Any = None, key: str | None = None, **kwargs) -> list[Any]:
        opts = list(options)
        if default is None:
            default_val = []
        elif isinstance(default, (list, tuple)):
            default_val = list(default)
        else:
            default_val = [default]
        val = self._resolve_widget_value("multiselect", label, key, default_val)
        return self._record_widget("multiselect", label, val, options=opts, default=default_val, key=key)

    def pills(self, label: str, options: Any = (), selection_mode: str = "single", default: Any = None, key: str | None = None, **kwargs) -> Any:
        opts = list(options)
        default_val = default if default is not None else ([] if selection_mode == "multi" else (opts[0] if opts else None))
        val = self._resolve_widget_value("pills", label, key, default_val)
        return self._record_widget("pills", label, val, options=opts, selection_mode=selection_mode, default=default_val, key=key)

    def slider(self, label: str, min_value: Any = None, max_value: Any = None, value: Any = None, step: Any = None, key: str | None = None, **kwargs) -> Any:
        if value is not None:
            default_val = value
        elif min_value is not None:
            default_val = min_value
        else:
            default_val = 0
        val = self._resolve_widget_value("slider", label, key, default_val)
        return self._record_widget("slider", label, val, min_value=min_value, max_value=max_value, default=value, step=step, key=key)

    def number_input(self, label: str, min_value: Any = None, max_value: Any = None, value: Any = "min", step: Any = None, key: str | None = None, **kwargs) -> Any:
        if value != "min":
            default_val = value
        elif min_value is not None:
            default_val = min_value
        else:
            default_val = 0
        val = self._resolve_widget_value("number_input", label, key, default_val)
        return self._record_widget("number_input", label, val, min_value=min_value, max_value=max_value, value=value, key=key)

    def text_input(self, label: str, value: str = "", key: str | None = None, **kwargs) -> str:
        val = self._resolve_widget_value("text_input", label, key, value)
        return self._record_widget("text_input", label, val, default=value, key=key)

    def text_area(self, label: str, value: str = "", key: str | None = None, **kwargs) -> str:
        val = self._resolve_widget_value("text_area", label, key, value)
        return self._record_widget("text_area", label, val, default=value, key=key)

    def checkbox(self, label: str, value: bool = False, key: str | None = None, **kwargs) -> bool:
        val = bool(self._resolve_widget_value("checkbox", label, key, value))
        return self._record_widget("checkbox", label, val, default=value, key=key)

    def toggle(self, label: str, value: bool = False, key: str | None = None, **kwargs) -> bool:
        val = bool(self._resolve_widget_value("toggle", label, key, value))
        return self._record_widget("toggle", label, val, default=value, key=key)

    def button(self, label: str, key: str | None = None, **kwargs) -> bool:
        val = bool(self._resolve_widget_value("button", label, key, False))
        return self._record_widget("button", label, val, key=key)

    def form_submit_button(self, label: str = "Submit", **kwargs) -> bool:
        val = bool(self._resolve_widget_value("form_submit_button", label, None, False))
        return self._record_widget("form_submit_button", label, val)

    def columns(self, spec: int | list[int | float], **kwargs) -> list[MockContainer]:
        count = spec if isinstance(spec, int) else len(spec)
        self.layout_calls.append({"kind": "columns", "spec": spec, "scope": self._current_scope()})
        return [MockContainer(self, f"col{i}") for i in range(count)]

    def container(self, *args, **kwargs) -> MockContainer:
        self.layout_calls.append({"kind": "container", "kwargs": kwargs, "scope": self._current_scope()})
        return MockContainer(self, "container")

    def expander(self, label: str, *args, **kwargs) -> MockContainer:
        self.layout_calls.append({"kind": "expander", "label": label, "scope": self._current_scope()})
        return MockContainer(self, f"expander:{label}")

    def form(self, key: str, *args, **kwargs) -> MockContainer:
        self.layout_calls.append({"kind": "form", "key": key, "scope": self._current_scope()})
        return MockContainer(self, f"form:{key}")

    def _record_chart(self, kind: str, data: Any = None, **kwargs) -> None:
        try:
            data_copy = data.copy() if hasattr(data, "copy") else copy.deepcopy(data)
        except Exception:
            data_copy = data
        self.chart_calls.append({
            "kind": kind,
            "data": data_copy,
            "scope": self._current_scope(),
            **kwargs,
        })

    def bar_chart(self, data: Any = None, **kwargs) -> None:
        self._record_chart("bar_chart", data=data, **kwargs)

    def line_chart(self, data: Any = None, **kwargs) -> None:
        self._record_chart("line_chart", data=data, **kwargs)

    def area_chart(self, data: Any = None, **kwargs) -> None:
        self._record_chart("area_chart", data=data, **kwargs)

    def scatter_chart(self, data: Any = None, **kwargs) -> None:
        self._record_chart("scatter_chart", data=data, **kwargs)


@dataclass
class ExecutionResult:
    success: bool
    stdout: str = ""
    error: str | None = None
    namespace: dict[str, Any] = field(default_factory=dict)


def _check_ast_safety(code: str) -> str | None:
    """Validate syntax and reject obviously dangerous builtins/calls."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        line_info = f" (line {exc.lineno})" if exc.lineno else ""
        return f"SyntaxError{line_info}: {exc.msg}"

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                if root in {"os", "subprocess", "shutil", "sys", "socket", "pathlib"}:
                    return f"SecurityError: importing '{root}' is disabled in the practice sandbox."
        elif isinstance(node, ast.ImportFrom):
            root = (node.module or "").split(".")[0]
            if root in {"os", "subprocess", "shutil", "sys", "socket", "pathlib"}:
                return f"SecurityError: importing from '{root}' is disabled in the practice sandbox."
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_NAMES:
                return f"SecurityError: calling '{node.func.id}()' is disabled in the practice sandbox."
            if isinstance(node.func, ast.Attribute) and node.func.attr in FORBIDDEN_ATTRS:
                return f"SecurityError: calling '.{node.func.attr}()' is disabled in the practice sandbox."
    return None


def splice_blanks(template: str, blanks: dict[str, str], allow_empty: bool = False) -> tuple[str, str | None]:
    """Splice user blank strings into placeholders ___1___, ___2___, etc."""
    placeholders = sorted(set(re.findall(r"___(\d+)___", template)), key=int)
    spliced = template
    for key in placeholders:
        raw_val = blanks.get(key, "")
        val = raw_val.strip() if isinstance(raw_val, str) else str(raw_val).strip()
        if not val and not allow_empty:
            return "", f"Blank {key} is empty. Please fill in all blanks before running."
        if "\n" in val or "\r" in val:
            return "", f"Blank {key} must be a single line (exam blanks cannot span multiple lines)."
        token = f"___" + key + "___"
        # Handle optional leading dot before indexing like .___6___ with "['href']"
        if val.startswith("[") and f".{token}" in spliced:
            spliced = spliced.replace(f".{token}", val)
        else:
            spliced = spliced.replace(token, val)
    return spliced, None


def _get_st_ctx() -> tuple[Any, Any]:
    """Return (ctx, add_script_run_ctx_fn) if running inside Streamlit, else (None, None)."""
    try:
        from streamlit.runtime.scriptrunner_utils.script_run_context import (
            add_script_run_ctx,
            get_script_run_ctx,
        )
        return get_script_run_ctx(suppress_warning=True), add_script_run_ctx
    except Exception:
        try:
            from streamlit.runtime.scriptrunner import add_script_run_ctx, get_script_run_ctx
            return get_script_run_ctx(), add_script_run_ctx
        except Exception:
            return None, None


def _run_exec_sync(code: str, ns: dict[str, Any], st_ctx: Any = None, add_ctx_fn: Any = None) -> tuple[str, str | None]:
    if st_ctx is not None and add_ctx_fn is not None:
        try:
            add_ctx_fn(threading.current_thread(), st_ctx)
        except Exception:
            pass
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(code, "<sandbox>", "exec"), ns)
        return buf.getvalue(), None
    except Exception:
        tb = traceback.format_exc(limit=4)
        return buf.getvalue(), tb


class _SandboxTimeout(BaseException):
    """Internal BaseException injected to unwind runaway sandbox threads."""


def _interrupt_thread(thread: threading.Thread) -> None:
    """Best-effort async _SandboxTimeout injection for runaway Python loops in CPython."""
    if thread.ident is None:
        return
    try:
        set_async = ctypes.pythonapi.PyThreadState_SetAsyncExc
        set_async.argtypes = [ctypes.c_ulong, ctypes.py_object]
        set_async.restype = ctypes.c_int
        rc = set_async(thread.ident, _SandboxTimeout)
        if rc > 1:
            set_async(thread.ident, None)
        thread.join(timeout=0.1)
    except Exception:
        pass


def call_with_timeout(fn: Callable[..., Any], *args: Any, timeout_sec: float = 2.0, **kwargs: Any) -> Any:
    """Invoke a student-defined callable with a non-blocking daemon-thread timeout."""
    result_box: dict[str, Any] = {}
    err_box: dict[str, BaseException] = {}

    def _runner() -> None:
        try:
            result_box["val"] = fn(*args, **kwargs)
        except _SandboxTimeout:
            pass
        except BaseException as exc:
            err_box["exc"] = exc

    t = threading.Thread(target=_runner, daemon=True)
    t.start()
    t.join(timeout=timeout_sec)
    if t.is_alive():
        _interrupt_thread(t)
        raise TimeoutError(f"Function call exceeded {timeout_sec:.1f}s timeout.")
    if "exc" in err_box:
        raise err_box["exc"]
    return result_box.get("val")


def execute_code(
    code: str,
    extra_globals: dict[str, Any] | None = None,
    timeout_sec: float = 3.0,
) -> ExecutionResult:
    """Safely execute Python code in an isolated namespace with stdout capture and timeout."""
    safety_err = _check_ast_safety(code)
    if safety_err:
        return ExecutionResult(success=False, error=safety_err)

    safe_builtins = dict(vars(builtins))
    orig_import = builtins.__import__

    ns: dict[str, Any] = {
        "__name__": "__main__",
        "pd": pd,
        "bs4": bs4,
        "BeautifulSoup": BeautifulSoup,
        "math": math,
        "re": re,
    }
    if extra_globals:
        ns.update(extra_globals)

    if "st" in ns:
        st_proxy = ns["st"]

        def _sandbox_import(name, globals=None, locals=None, fromlist=(), level=0):
            if name == "streamlit" or name.startswith("streamlit."):
                return st_proxy
            return orig_import(name, globals, locals, fromlist, level)

        safe_builtins["__import__"] = _sandbox_import

    ns["__builtins__"] = safe_builtins

    st_ctx, add_ctx_fn = (None, None)
    if "st" in ns and not isinstance(ns["st"], MockSt):
        st_ctx, add_ctx_fn = _get_st_ctx()

    out_box: dict[str, Any] = {}

    def _runner() -> None:
        try:
            out_box["res"] = _run_exec_sync(code, ns, st_ctx, add_ctx_fn)
        except _SandboxTimeout:
            pass

    t = threading.Thread(target=_runner, daemon=True)
    t.start()
    t.join(timeout=timeout_sec)
    if t.is_alive():
        _interrupt_thread(t)
        return ExecutionResult(
            success=False,
            error=f"TimeoutError: Code took longer than {timeout_sec:.1f}s (check for infinite loops).",
            namespace=ns,
        )

    stdout, err = out_box.get("res", ("", "Execution failed unexpectedly."))
    return ExecutionResult(success=(err is None), stdout=stdout, error=err, namespace=ns)
