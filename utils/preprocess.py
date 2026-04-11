import json

def clean_data(input_file, output_file):
    with open(input_file) as f:
        data = json.load(f)

    cleaned = []
    for item in data:
        if item["input"] != item["output"]:
            cleaned.append(item)

    with open(output_file, "w") as f:
        json.dump(cleaned, f, indent=2)