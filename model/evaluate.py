"""Measure accuracy on the held-out test set.  Run from the project root:
    python model/evaluate.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from model.infer import fix_code  # noqa: E402


def norm(s: str) -> str:
    return "\n".join(line.rstrip() for line in s.strip().splitlines())


def main():
    test_path = os.path.join(ROOT, "data", "test.json")
    with open(test_path, encoding="utf-8") as f:
        test = json.load(f)

    if not test:
        raise ValueError(f"Test set at {test_path} is empty. Run `python utils/generate_data.py` first.")

    exact = 0
    valid = 0
    failures = []
    for ex in test:
        res = fix_code(ex["input"])
        pred = res["fixed_code"]
        ok = norm(pred) == norm(ex["output"])
        exact += int(ok)
        valid += int(res["is_valid_python"])
        if not ok and len(failures) < 20:
            failures.append({"input": ex["input"], "expected": ex["output"], "got": pred})

    n = len(test)
    result = {
        "test_samples": n,
        "exact_match": round(exact / n, 4),
        "valid_python_output": round(valid / n, 4),
        "sample_failures": failures,
    }
    out_path = os.path.join(ROOT, "model", "eval_results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"Test samples: {n}")
    print(f"Exact match:  {exact / n:.1%}")
    print(f"Valid Python: {valid / n:.1%}")
    print("Details saved to model/eval_results.json")


if __name__ == "__main__":
    main()
