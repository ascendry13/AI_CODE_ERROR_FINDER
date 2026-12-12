"""Measure accuracy on the held-out test set.  Run from the project root:
    python model/evaluate.py
"""
import ast
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from model.infer import fix_code  # noqa: E402


def norm(s):
    return "\n".join(line.rstrip() for line in s.strip().splitlines())


def is_valid(code):
    try:
        ast.parse(code)
        return True
    except (SyntaxError, ValueError):
        return False


def main():
    with open(os.path.join(ROOT, "data", "test.json"), encoding="utf-8") as f:
        test = json.load(f)

    exact = valid = 0
    failures = []
    for ex in test:
        pred = fix_code(ex["input"])
        ok = norm(pred) == norm(ex["output"])
        exact += ok
        valid += is_valid(pred)
        if not ok and len(failures) < 20:
            failures.append({"input": ex["input"], "expected": ex["output"], "got": pred})

    n = len(test)
    result = {"test_samples": n,
              "exact_match": round(exact / n, 4),
              "valid_python_output": round(valid / n, 4),
              "sample_failures": failures}
    with open(os.path.join(ROOT, "model", "eval_results.json"), "w") as f:
        json.dump(result, f, indent=2)
    print(f"Test samples: {n}")
    print(f"Exact match:  {exact / n:.1%}")
    print(f"Valid Python: {valid / n:.1%}")
    print("Details saved to model/eval_results.json")


if __name__ == "__main__":
    main()
