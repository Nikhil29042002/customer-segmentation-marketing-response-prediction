"""Static checks only. Desktop remains responsible for M and DAX evaluation."""

import json
import re

import pandas as pd

from src.config import BI, ROOT


def test_m_headers():
    text = (ROOT / "powerbi/power_query.m").read_text()
    mappings = re.findall(r'= Read\("(\w+)", (.*)\)', text)
    assert len(mappings) == 8
    for table, types in mappings:
        assert re.findall(r'\{"(\w+)",', types) == list(
            pd.read_csv(BI / (table + ".csv"), nrows=0)
        )


def test_theme():
    assert len(json.loads((ROOT / "powerbi/theme.json").read_text())["dataColors"]) >= 3


def test_unique_measures():
    names = [
        line.split(" = ")[0]
        for line in (ROOT / "powerbi/dax_measures.txt").read_text().splitlines()
        if line.strip()
    ]
    assert len(names) == len(set(names)) >= 15
