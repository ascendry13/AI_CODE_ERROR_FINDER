from fastapi.testclient import TestClient

import app.main as main_module
from app.llm import MissingApiKeyError


def test_health_endpoint(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "AIzaFakeSecretKeyForTesting12345")
    client = TestClient(main_module.app)
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["api_key_configured"] is True
    assert "AIzaFake" not in resp.text


def test_root_serves_html():
    client = TestClient(main_module.app)
    resp = client.get("/")
    assert resp.status_code == 200
    assert "AI Code Error Finder" in resp.text


def test_fix_endpoint_success(monkeypatch):
    async def fake_analyze(code, language):
        return {
            "language": "python",
            "errors": [
                {
                    "line": 1,
                    "column": 18,
                    "severity": "error",
                    "message": "Missing colon",
                    "fix": "Add ':' after range(3)",
                }
            ],
            "fixed_code": "for i in range(3):\n    print(i)",
            "explanation": "Added the missing colon on line 1.",
        }

    monkeypatch.setattr(main_module, "analyze_and_fix", fake_analyze)
    client = TestClient(main_module.app)
    resp = client.post("/fix", json={"code": "for i in range(3)\n    print(i)", "language": "auto"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["language"] == "python"
    assert data["changed_lines"] == [1]
    assert data["validation"]["checked"] is True
    assert data["validation"]["valid"] is True


def test_fix_validation_errors():
    client = TestClient(main_module.app)
    assert client.post("/fix", json={"code": "   ", "language": "auto"}).status_code == 400
    assert client.post("/fix", json={"code": "x" * 8001, "language": "python"}).status_code == 400


def test_fix_missing_key_returns_503(monkeypatch):
    async def fake_missing(_code, _lang):
        raise MissingApiKeyError("LLM_API_KEY is not configured.")

    monkeypatch.setattr(main_module, "analyze_and_fix", fake_missing)
    client = TestClient(main_module.app)
    resp = client.post("/fix", json={"code": "print(1)", "language": "python"})
    assert resp.status_code == 503


def test_fix_rate_limiting(monkeypatch):
    async def fake_analyze(code, language):
        return {
            "language": "python",
            "errors": [],
            "fixed_code": code,
            "explanation": "OK",
        }

    monkeypatch.setattr(main_module, "analyze_and_fix", fake_analyze)
    client = TestClient(main_module.app)
    for _ in range(20):
        r = client.post("/fix", json={"code": "print(1)", "language": "python"})
        assert r.status_code == 200
    blocked = client.post("/fix", json={"code": "print(1)", "language": "python"})
    assert blocked.status_code == 429
