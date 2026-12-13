"""Validate PBIR files with cached Microsoft Fabric JSON schemas."""

import json
from functools import lru_cache
from pathlib import Path

import requests
from jsonschema import Draft7Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

base = Path(__file__).resolve().parent
cache = base.parent / ".schema-cache"


@lru_cache(None)
def retrieve(uri):
    if not uri.startswith("https://developer.microsoft.com/json-schemas/"):
        raise ValueError(uri)
    path = cache / uri.split("json-schemas/")[1]
    if not path.exists():
        response = requests.get(uri, timeout=30)
        response.raise_for_status()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(response.content)
    return Resource.from_contents(json.loads(path.read_bytes()), default_specification=DRAFT7)


def check():
    registry = Registry(retrieve=retrieve)
    count = 0
    unavailable = set()
    folder = base / "Marketing.Report/definition"
    for item in ("report.json", "version.json", "pages/pages.json"):
        if not (folder / item).is_file():
            raise FileNotFoundError(folder / item)
    for page in json.loads((folder / "pages/pages.json").read_bytes())["pageOrder"]:
        if not (folder / "pages" / page / "page.json").is_file():
            raise FileNotFoundError(page)
    files = [
        base / "Marketing.pbip",
        base / "Marketing.SemanticModel/definition.pbism",
        base / "Marketing.Report/definition.pbir",
        *(base / "Marketing.Report/definition").rglob("*.json"),
    ]
    for path in files:
        obj = json.loads(path.read_bytes())
        if "$schema" not in obj:
            if path.suffix == ".pbip":
                assert obj["artifacts"][0]["report"]["path"] == "Marketing.Report"
            elif path.suffix == ".pbir":
                assert obj["datasetReference"]["byPath"]["path"] == "../Marketing.SemanticModel"
            elif path.suffix == ".pbism":
                assert obj["version"] and (path.parent / "definition/model.tmdl").is_file()
            else:
                raise ValueError(path)
            continue
        if obj["$schema"] in unavailable:
            continue
        try:
            schema = retrieve(obj["$schema"]).contents
        except requests.HTTPError as exc:
            if exc.response.status_code != 404:
                raise
            unavailable.add(obj["$schema"])
            print("Schema unavailable (404), JSON parsed only:", obj["$schema"])
            continue
        validator = Draft7Validator(schema, registry=registry)
        error = next(validator.iter_errors(obj), None)
        if error:
            raise ValueError(path, error.json_path, error.message[:500])
        count += 1
    print("Schema validated", count)


if __name__ == "__main__":
    check()
