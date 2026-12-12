import json
import random


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(data, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def clean_pairs(data):
    """Drop empty rows, rows where input == output, and duplicate inputs."""
    seen, cleaned = set(), []
    for item in data:
        inp = str(item.get("input", "")).strip()
        out = str(item.get("output", "")).strip()
        if not inp or not out or inp == out or inp in seen:
            continue
        seen.add(inp)
        cleaned.append({**item, "input": inp, "output": out})
    return cleaned


def split_data(data, train=0.8, val=0.1, seed=42):
    """Shuffle and split into train / validation / test lists."""
    data = data[:]
    random.Random(seed).shuffle(data)
    n_train = int(len(data) * train)
    n_val = int(len(data) * val)
    return data[:n_train], data[n_train:n_train + n_val], data[n_train + n_val:]


def clean_data(input_file, output_file):
    """Kept for backward compatibility with the original script."""
    save_json(clean_pairs(load_json(input_file)), output_file)
