import json


def write_json(path, values: dict) -> None:
    path.write_text(json.dumps(values, indent=2, allow_nan=False), encoding="utf8")


def ratio(a: float, b: float) -> float:
    return float(a / b) if b else 0.0
