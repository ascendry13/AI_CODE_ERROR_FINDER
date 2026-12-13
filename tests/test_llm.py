import json

import pytest

import app.llm as llm


def test_pick_best_flash_model():
    models = ["models/gemini-1.5-pro", "models/gemini-2.0-flash", "models/gemini-2.5-flash"]
    assert llm.pick_best_flash_model(models) == "gemini-2.5-flash"


def test_parse_and_normalize_response_with_fences():
    raw = """```json
    {
      "language": "python",
      "errors": [{"line": 1, "column": 15, "severity": "error", "message": "Missing colon", "fix": "Add ':'"}],
      "fixed_code": "for i in range(3):\\n    print(i)",
      "explanation": "Added missing colon."
    }
    ```"""
    parsed = llm.parse_and_normalize_response(raw, "auto", max_lines=2)
    assert parsed["language"] == "python"
    assert len(parsed["errors"]) == 1
    assert parsed["errors"][0]["severity"] == "error"
    assert "for i in range(3):" in parsed["fixed_code"]


def test_parse_clamps_out_of_range_line_numbers():
    raw = json.dumps(
        {
            "language": "python",
            "errors": [{"line": 999, "column": None, "severity": "error", "message": "Err", "fix": "Fix"}],
            "fixed_code": "print(1)",
            "explanation": "Fixed.",
        }
    )
    parsed = llm.parse_and_normalize_response(raw, "python", max_lines=3)
    assert parsed["errors"][0]["line"] == 3


@pytest.mark.asyncio
async def test_analyze_and_fix_retries_once_on_invalid_json(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key-1234567890")
    monkeypatch.setenv("LLM_MODEL", "gemini-2.5-flash")

    calls = {"count": 0}
    valid_json = json.dumps(
        {
            "language": "python",
            "errors": [{"line": 1, "column": 1, "severity": "error", "message": "Typo", "fix": "Use print"}],
            "fixed_code": "print('hi')",
            "explanation": "Fixed typo.",
        }
    )

    async def fake_chat(*_args, **_kwargs):
        calls["count"] += 1
        return "not valid json" if calls["count"] == 1 else valid_json

    monkeypatch.setattr(llm, "_call_chat_completion", fake_chat)
    res = await llm.analyze_and_fix("pritn('hi')", "python")
    assert calls["count"] == 2
    assert res["fixed_code"] == "print('hi')"


@pytest.mark.asyncio
async def test_analyze_and_fix_missing_key(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    with pytest.raises(llm.MissingApiKeyError):
        await llm.analyze_and_fix("print(1)", "python")
