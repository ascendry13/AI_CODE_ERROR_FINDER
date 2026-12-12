import pytest

import model.infer as infer


def test_fix_code_with_mock(monkeypatch):
    monkeypatch.setattr(infer, "_generate_fix", lambda code: "print('hello')")
    res = infer.fix_code("pritn('hello')")
    assert res["fixed_code"] == "print('hello')"
    assert res["changed_lines"] == [1]
    assert res["is_valid_python"] is True
    assert "pritn" in res["explanation"]


def test_fix_code_rejects_empty():
    with pytest.raises(ValueError):
        infer.fix_code("   ")
