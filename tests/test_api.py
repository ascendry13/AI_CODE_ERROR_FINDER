from fastapi.testclient import TestClient

import backend.app as app_module


def test_health_endpoint():
    client = TestClient(app_module.app)
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert "model_loaded" in body


def test_frontend_served_at_root():
    client = TestClient(app_module.app)
    resp = client.get("/")
    assert resp.status_code == 200
    assert "AI Code Error Finder" in resp.text


def test_fix_endpoint_success(monkeypatch):
    def fake_fix(code):
        return {
            "fixed_code": "print('hello')",
            "changed_lines": [1],
            "is_valid_python": True,
            "explanation": "Changed 'pritn' to 'print' on line 1",
        }

    monkeypatch.setattr(app_module, "fix_code", fake_fix)
    client = TestClient(app_module.app)
    resp = client.post("/fix", json={"code": "pritn('hello')"})
    assert resp.status_code == 200
    assert resp.json()["fixed_code"] == "print('hello')"
    assert resp.json()["is_valid_python"] is True


def test_fix_validation_errors():
    client = TestClient(app_module.app)

    empty_resp = client.post("/fix", json={"code": "   "})
    assert empty_resp.status_code == 400

    long_resp = client.post("/fix", json={"code": "a" * 4001})
    assert long_resp.status_code == 400


def test_fix_missing_model_returns_503(monkeypatch):
    def missing_model(_code):
        raise FileNotFoundError("Model weights missing")

    monkeypatch.setattr(app_module, "fix_code", missing_model)
    client = TestClient(app_module.app)
    resp = client.post("/fix", json={"code": "pritn(1)"})
    assert resp.status_code == 503
