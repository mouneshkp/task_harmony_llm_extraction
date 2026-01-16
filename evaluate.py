import json


FIELDS = [
    "product_line",
    "origin_port_code",
    "origin_port_name",
    "destination_port_code",
    "destination_port_name",
    "incoterm",
    "cargo_weight_kg",
    "cargo_cbm",
    "is_dangerous",
]


def normalize(v):
    if v is None:
        return None
    if isinstance(v, str):
        return v.strip().lower()
    return v


def main():
    with open("output.json") as f:
        preds = {x["id"]: x for x in json.load(f)}

    with open("ground_truth.json") as f:
        truth = {x["id"]: x for x in json.load(f)}

    total = 0
    correct = 0
    field_scores = {f: 0 for f in FIELDS}

    for id_, gt in truth.items():
        pr = preds.get(id_)
        for field in FIELDS:
            total += 1
            if normalize(pr[field]) == normalize(gt[field]):
                correct += 1
                field_scores[field] += 1

    print("Field Accuracy:")
    for f in FIELDS:
        print(f"{f}: {field_scores[f] / len(truth) * 100:.2f}%")

    print("\nOverall Accuracy:", round(correct / total * 100, 2), "%")


if __name__ == "__main__":
    main()
