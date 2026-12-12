import ast

from utils.generate_data import build, parses
from utils.preprocessor import clean_pairs, split_data


def test_build_outputs_parse_and_inputs_differ():
    pairs = build(n=200, seed=123)
    assert len(pairs) > 50
    for item in pairs:
        assert item["input"] != item["output"]
        assert parses(item["output"])
        ast.parse(item["output"])
        assert item["explanation"]


def test_clean_pairs_removes_invalid_and_duplicates():
    raw = [
        {"input": "", "output": "print(1)"},
        {"input": "print(1)", "output": "print(1)"},
        {"input": "pritn(1)", "output": "print(1)"},
        {"input": "pritn(1)", "output": "print(1)"},
    ]
    cleaned = clean_pairs(raw)
    assert len(cleaned) == 1
    assert cleaned[0]["input"] == "pritn(1)"


def test_split_data_ratios():
    data = [{"input": f"a{i}", "output": f"b{i}"} for i in range(100)]
    train, val, test = split_data(data, train=0.8, val=0.1, seed=42)
    assert len(train) == 80
    assert len(val) == 10
    assert len(test) == 10
