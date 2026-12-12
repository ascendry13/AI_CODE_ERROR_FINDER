"""Pure-Python syntax analysis, diffing, and human-readable fix explanations."""

import ast
from difflib import SequenceMatcher
import re


def detect_error(code: str) -> dict | None:
    """Return details of the first Python syntax error, or None if the code parses."""
    try:
        ast.parse(code)
        return None
    except SyntaxError as e:
        return {"msg": e.msg, "line": e.lineno}
    except ValueError as e:
        return {"msg": str(e), "line": None}


def is_valid_python(code: str) -> bool:
    """Return True if `code` parses cleanly with Python's `ast.parse`."""
    return detect_error(code) is None


def changed_lines(old: str, new: str) -> list[int]:
    """Return 1-based line numbers in `new` that differ from `old`."""
    a, b = old.splitlines(), new.splitlines()
    lines: list[int] = []
    for tag, _, _, j1, j2 in SequenceMatcher(None, a, b).get_opcodes():
        if tag != "equal":
            lines.extend(range(j1 + 1, j2 + 1))
    return lines


def _describe_line_change(old_line: str, new_line: str, line_no: int) -> str | None:
    """Infer a concise description for a single modified line."""
    old_s = old_line.rstrip()
    new_s = new_line.rstrip()

    if old_s.lstrip() == new_s.lstrip() and old_s != new_s:
        return f"Fixed indentation on line {line_no}"

    if not old_s.endswith(":") and new_s.endswith(":") and new_s[:-1].rstrip() == old_s:
        return f"Added missing ':' on line {line_no}"

    if " = " in old_s and " == " in new_s and old_s.replace(" = ", " == ", 1) == new_s:
        return f"Replaced '=' with '==' on line {line_no}"

    for opener, closer in (("(", ")"), ("[", "]"), ("{", "}")):
        if new_s.count(closer) > old_s.count(closer):
            return f"Added missing '{closer}' on line {line_no}"

    for quote in ("'", '"'):
        if new_s.count(quote) > old_s.count(quote):
            return f"Added missing closing quote ({quote}) on line {line_no}"

    old_words = re.findall(r"[A-Za-z_]\w*", old_s)
    new_words = re.findall(r"[A-Za-z_]\w*", new_s)
    if len(old_words) == len(new_words):
        diffs = [(o, n) for o, n in zip(old_words, new_words) if o != n]
        if len(diffs) == 1:
            o, n = diffs[0]
            return f"Changed '{o}' to '{n}' on line {line_no}"

    return None


def explain_changes(
    original: str,
    fixed: str,
    syntax_error: dict | None = None,
) -> str:
    """Build a short explanation from the line diff and any detected syntax error."""
    if original.strip() == fixed.strip():
        if syntax_error:
            where = f" (line {syntax_error['line']})" if syntax_error.get("line") else ""
            return f"No changes made; syntax error remains: {syntax_error['msg']}{where}"
        return "No changes needed; code is already valid Python"

    a = original.splitlines()
    b = fixed.splitlines()
    notes: list[str] = []

    for tag, i1, i2, j1, j2 in SequenceMatcher(None, a, b).get_opcodes():
        if tag == "equal":
            continue
        if tag == "replace" and (i2 - i1) == (j2 - j1):
            for offset in range(i2 - i1):
                desc = _describe_line_change(a[i1 + offset], b[j1 + offset], j1 + offset + 1)
                if desc and desc not in notes:
                    notes.append(desc)
        elif tag == "insert":
            notes.append(f"Added line(s) {', '.join(str(k + 1) for k in range(j1, j2))}")
        elif tag == "delete":
            notes.append(f"Removed line(s) {', '.join(str(k + 1) for k in range(i1, i2))}")

    if not notes:
        diff = changed_lines(original, fixed)
        if diff:
            notes.append(f"Updated line(s) {', '.join(str(n) for n in diff)}")
        else:
            notes.append("Applied model-based code fix")

    if syntax_error:
        where = f" on line {syntax_error['line']}" if syntax_error.get("line") else ""
        notes.append(f"Detected syntax error: {syntax_error['msg']}{where}")

    return "; ".join(notes)
