"""Best-effort syntax validation (without executing user code) and diff helpers."""

import ast
from difflib import SequenceMatcher
import os
import subprocess
import tempfile

from app.security import sanitize_error_message

VALIDATION_TIMEOUT_SECONDS = 5

_LANG_ALIASES = {
    "py": "python",
    "python": "python",
    "js": "javascript",
    "javascript": "javascript",
    "c": "c",
    "cpp": "cpp",
    "c++": "cpp",
    "php": "php",
    "go": "go",
    "golang": "go",
}

_SUBPROCESS_VALIDATORS = {
    "javascript": ("node --check", ".js", lambda p: ["node", "--check", p]),
    "c": ("gcc -fsyntax-only", ".c", lambda p: ["gcc", "-fsyntax-only", p]),
    "cpp": ("g++ -fsyntax-only", ".cpp", lambda p: ["g++", "-fsyntax-only", p]),
    "php": ("php -l", ".php", lambda p: ["php", "-l", p]),
    "go": ("gofmt -e", ".go", lambda p: ["gofmt", "-e", p]),
}


def changed_lines(old: str, new: str) -> list[int]:
    """Return 1-based line numbers in `new` that differ from `old`."""
    a = old.splitlines()
    b = new.splitlines()
    lines: list[int] = []
    for tag, _, _, j1, j2 in SequenceMatcher(None, a, b).get_opcodes():
        if tag != "equal":
            lines.extend(range(j1 + 1, j2 + 1))
    return lines


def validate_code(code: str, language: str) -> dict:
    """Validate syntax of `code` without executing it."""
    norm_lang = _LANG_ALIASES.get((language or "").strip().lower(), "")

    if norm_lang == "python":
        try:
            ast.parse(code)
            return {
                "checked": True,
                "valid": True,
                "tool": "ast.parse",
                "message": "Syntax is valid",
            }
        except SyntaxError as exc:
            where = f" (line {exc.lineno})" if exc.lineno else ""
            return {
                "checked": True,
                "valid": False,
                "tool": "ast.parse",
                "message": sanitize_error_message(f"{exc.msg}{where}"),
            }
        except ValueError as exc:
            return {
                "checked": True,
                "valid": False,
                "tool": "ast.parse",
                "message": sanitize_error_message(str(exc)),
            }

    if norm_lang not in _SUBPROCESS_VALIDATORS:
        return {
            "checked": False,
            "valid": None,
            "tool": None,
            "message": "validator not available for this language",
        }

    tool_name, ext, cmd_builder = _SUBPROCESS_VALIDATORS[norm_lang]
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = os.path.join(tmpdir, f"snippet{ext}")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(code)

        try:
            proc = subprocess.run(
                cmd_builder(file_path),
                capture_output=True,
                text=True,
                timeout=VALIDATION_TIMEOUT_SECONDS,
            )
        except FileNotFoundError:
            return {
                "checked": False,
                "valid": None,
                "tool": tool_name,
                "message": "validator not available for this language",
            }
        except subprocess.TimeoutExpired:
            return {
                "checked": True,
                "valid": False,
                "tool": tool_name,
                "message": f"Validation timed out after {VALIDATION_TIMEOUT_SECONDS}s",
            }

    if proc.returncode == 0:
        return {
            "checked": True,
            "valid": True,
            "tool": tool_name,
            "message": "Syntax is valid",
        }

    raw_output = (proc.stderr or proc.stdout or "Syntax error detected").strip()
    cleaned = raw_output.replace(file_path, f"snippet{ext}").replace(tmpdir, "")
    return {
        "checked": True,
        "valid": False,
        "tool": tool_name,
        "message": sanitize_error_message(cleaned),
    }
