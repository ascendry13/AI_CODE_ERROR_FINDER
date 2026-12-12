from core.analysis import changed_lines, detect_error, explain_changes, is_valid_python


def test_detect_error_and_is_valid():
    assert detect_error("x = 1\nprint(x)") is None
    assert is_valid_python("x = 1\nprint(x)") is True

    err = detect_error("for i in range(5)\n    print(i)")
    assert err is not None
    assert err["line"] == 1
    assert is_valid_python("for i in range(5)\n    print(i)") is False


def test_changed_lines():
    old = "a = 1\nb = 2\nc = 3"
    new = "a = 1\nb = 20\nc = 3"
    assert changed_lines(old, new) == [2]


def test_explain_changes_patterns():
    assert "pritn" in explain_changes("pritn('hi')", "print('hi')")
    assert "':" in explain_changes("if x > 1\n    print(x)", "if x > 1:\n    print(x)")
    assert "==" in explain_changes("if x = 1:\n    pass", "if x == 1:\n    pass")
    assert "indentation" in explain_changes("if True:\nprint(1)", "if True:\n    print(1)").lower()
    assert "No changes needed" in explain_changes("print(1)", "print(1)")
