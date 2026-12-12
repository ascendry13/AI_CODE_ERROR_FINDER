"""Generate synthetic (buggy -> fixed) Python pairs and write train/val/test splits.

Usage (from the project root):
    python utils/generate_data.py --n 8000
    python utils/generate_data.py --n 8000 --merge     # also keep rows already in data/train.json
"""
import argparse
import ast
import os
import random
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from utils.preprocessor import clean_pairs, load_json, save_json, split_data  # noqa: E402

DATA_DIR = os.path.join(ROOT, "data")

NAMES = ["x", "y", "i", "n", "count", "total", "value", "result", "num", "data"]
FUNCS = ["add", "multiply", "greet", "square", "compute", "process", "check", "total_sum"]
CLASSES = ["Person", "Student", "Account", "Item", "Car"]
WORDS = ["hello", "world", "done", "ok", "python", "test", "start", "finished"]
KEYS = ["name", "age", "id", "score"]


def templates(r):
    v, v2 = r.sample(NAMES, 2)
    n, n2, n3 = (r.randint(1, 50) for _ in range(3))
    s, s2, k = r.choice(WORDS), r.choice(WORDS), r.choice(KEYS)
    f, c = r.choice(FUNCS), r.choice(CLASSES)
    return [
        f"print('{s}')",
        f'print("{s}")',
        f"{v} = {n}\nprint({v} + {n2})",
        f"for {v} in range({n}):\n    print({v})",
        f"for {v} in range({n}):\n    print({v} * {n2})",
        f"if {v} > {n}:\n    print('{s}')",
        f'if {v} == {n}:\n    print("{s}")\nelse:\n    print("{s2}")',
        f"def {f}({v}, {v2}):\n    return {v} + {v2}",
        f"def {f}({v}):\n    return {v} * {n}",
        f"while {v} < {n}:\n    {v} += 1",
        f"{v} = [{n}, {n2}, {n3}]\nprint(len({v}))",
        f"{v} = {{'{k}': {n}}}\nprint({v}['{k}'])",
        f"class {c}:\n    def __init__(self, {v}):\n        self.{v} = {v}",
        f"try:\n    {v} = int('{n}')\nexcept ValueError:\n    print('{s}')",
        f"with open('{s}.txt') as f:\n    {v} = f.read()",
        f"{v} = [i * {n} for i in range({n2})]\nprint({v})",
        f"import math\nprint(math.sqrt({n}))",
        # 12+ additional templates
        f'def {f}({v}, {v2}={n}):\n    return {v} + {v2}',
        f'def {f}({v}="{s}"):\n    print(f"Hello {{{v}}}")',
        f"for {v} in range({n}):\n    for {v2} in range({n2}):\n        print({v} + {v2})",
        f'print(f"{s}: {{{v}}} -> {{{n}}}")',
        f"{v} = [x for x in range({n}) if x % 2 == 0]\nprint(len({v}))",
        f"{v} = {{i: i * {n} for i in range({n2})}}\nprint({v})",
        f"try:\n    {v} = {n} / {n2}\nfinally:\n    print('{s}')",
        f"{f} = lambda {v}: {v} * {n}\nprint({f}({n2}))",
        f'if {v} < {n}:\n    print("{s}")\nelif {v} == {n}:\n    print("{s2}")\nelse:\n    print("other")',
        f"for idx, {v} in enumerate([{n}, {n2}, {n3}]):\n    print(idx, {v})",
        f"class {c}:\n    def describe(self):\n        return f'{c}({n})'",
        f"{v} = sorted([{n}, {n2}, {n3}], reverse=True)\nprint({v}[0])",
        f"def {f}(*args):\n    return sum(args)\nprint({f}({n}, {n2}))",
    ]


TYPOS = {
    "print": ["pritn", "prnt", "Print", "pirnt"],
    "range": ["rnage", "rage", "Range"],
    "return": ["retrun", "reutrn"],
    "def": ["dfe", "df"],
    "while": ["whlie", "wile"],
    "len": ["lne", "lenn"],
    "import": ["improt", "imprt"],
    "else": ["esle", "els"],
    "except": ["exept", "excpet"],
    "class": ["clas", "calss"],
    "finally": ["finaly", "fianlly"],
    "lambda": ["lamdba", "lamba"],
}


def m_typo(code, r):
    cands = [k for k in TYPOS if re.search(rf"\b{k}\b", code)]
    if not cands:
        return None
    k = r.choice(cands)
    t = r.choice(TYPOS[k])
    return re.sub(rf"\b{k}\b", t, code, count=1), f"Typo: '{k}' written as '{t}'"


def m_colon(code, r):
    lines = code.split("\n")
    idx = [i for i, line in enumerate(lines) if line.rstrip().endswith(":")]
    if not idx:
        return None
    i = r.choice(idx)
    lines[i] = lines[i].rstrip()[:-1]
    return "\n".join(lines), "Missing ':' at the end of the statement"


def m_bracket(code, r):
    pos = [i for i, c in enumerate(code) if c in ")]}"]
    if not pos:
        return None
    i = r.choice(pos)
    return code[:i] + code[i + 1:], f"Missing closing '{code[i]}'"


def m_quote(code, r):
    # Support both single and double quotes
    cands = []
    for q in ("'", '"'):
        pos = [i for i, c in enumerate(code) if c == q]
        if len(pos) >= 2:
            cands.extend((i, q) for i in pos[1::2])
    if not cands:
        return None
    i, q = r.choice(cands)
    return code[:i] + code[i + 1:], f"Missing closing quote ({q})"


def m_indent(code, r):
    lines = code.split("\n")
    idx = [i for i, line in enumerate(lines) if line.startswith("    ")]
    if not idx:
        return None
    i = r.choice(idx)
    mode = r.choice(["strip", "two_spaces", "tab"])
    if mode == "strip":
        lines[i] = lines[i][4:]
    elif mode == "two_spaces":
        lines[i] = "  " + lines[i][4:]
    else:
        lines[i] = "\t" + lines[i][4:]
    return "\n".join(lines), "Incorrect indentation"


def m_eq(code, r):
    if " == " not in code:
        return None
    return code.replace(" == ", " = ", 1), "Used '=' instead of '=='"


# (function, guaranteed to produce a syntax error?)
MUTATIONS = [
    (m_typo, False),
    (m_colon, True),
    (m_bracket, True),
    (m_quote, True),
    (m_indent, False),  # 2-space or tab can still parse in single-line blocks; checked below
    (m_eq, True),
]


def parses(code):
    try:
        ast.parse(code)
        return True
    except (SyntaxError, ValueError):
        return False


def build(n, seed):
    r = random.Random(seed)
    pairs, seen, attempts = [], set(), 0
    while len(pairs) < n and attempts < n * 60:
        attempts += 1
        good = r.choice(templates(r))
        bad, notes, needs_break = good, [], False
        for _ in range(2 if r.random() < 0.2 else 1):
            func, breaks = r.choice(MUTATIONS)
            res = func(bad, r)
            if res is None:
                continue
            bad, note = res
            notes.append(note)
            needs_break = needs_break or breaks
        if bad == good or bad in seen or (needs_break and parses(bad)):
            continue
        seen.add(bad)
        pairs.append({"input": bad, "output": good, "explanation": "; ".join(notes)})
    return pairs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=8000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument(
        "--merge",
        action="store_true",
        help="also keep pairs already in data/train.json",
    )
    args = ap.parse_args()

    data = build(args.n, args.seed)
    old_path = os.path.join(DATA_DIR, "train.json")
    if args.merge and os.path.exists(old_path):
        data = load_json(old_path) + data
    data = clean_pairs(data)

    train, val, test = split_data(data, seed=args.seed)
    os.makedirs(DATA_DIR, exist_ok=True)
    for name, part in (("train", train), ("val", val), ("test", test)):
        save_json(part, os.path.join(DATA_DIR, f"{name}.json"))
    print(f"train={len(train)} val={len(val)} test={len(test)}  -> {DATA_DIR}")


if __name__ == "__main__":
    main()
