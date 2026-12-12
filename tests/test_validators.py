import subprocess

from app.validators import changed_lines, validate_code


def test_python_validator_valid_and_invalid():
    ok = validate_code("def add(a, b):\n    return a + b\n", "python")
    assert ok["checked"] is True
    assert ok["valid"] is True
    assert ok["tool"] == "ast.parse"

    bad = validate_code("for i in range(3)\n    print(i)\n", "python")
    assert bad["checked"] is True
    assert bad["valid"] is False
    assert bad["tool"] == "ast.parse"


def test_validator_missing_tool(monkeypatch):
    def fake_run(*_args, **_kwargs):
        raise FileNotFoundError("tool not installed")

    monkeypatch.setattr(subprocess, "run", fake_run)
    res = validate_code("console.log(1);", "javascript")
    assert res["checked"] is False
    assert res["valid"] is None
    assert "validator not available" in res["message"]


def test_validator_unsupported_language():
    res = validate_code("SELECT * FROM users;", "sql")
    assert res["checked"] is False
    assert res["valid"] is None
    assert "validator not available" in res["message"]


def test_changed_lines():
    old = "a = 1\nb = 2\nc = 3"
    new = "a = 1\nb = 20\nc = 3\nd = 4"
    assert changed_lines(old, new) == [2, 4]
