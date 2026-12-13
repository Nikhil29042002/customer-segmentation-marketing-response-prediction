import json
import sqlite3

import pandas as pd

from prepare import FIELDS, RAW
from src.config import BI, DB, MET
from src.database import TABLES


def test_dimensions():
    assert pd.read_csv(RAW / "bank-full.csv", sep=";").shape == (45211, 17)


def test_fields(bank):
    assert list(bank)[1:18] == FIELDS


def test_ids(bank):
    assert bank.record_id.tolist() == list(range(1, 45212))


def test_target(bank):
    assert bank.y.value_counts().to_dict() == {0: 39922, 1: 5289}


def test_missing(bank):
    assert not bank.isna().any().any()


def test_negative(bank):
    assert (bank.balance < 0).sum() == 3766


def test_quality():
    assert json.loads((MET / "quality.json").read_text())["duplicates"] == 0


def test_integrity():
    with sqlite3.connect(DB) as db:
        assert db.execute("pragma integrity_check").fetchone() == ("ok",)
        assert not db.execute("pragma foreign_key_check").fetchall()


def test_sql(bank):
    with sqlite3.connect(DB) as db:
        assert db.execute("select count(*),avg(y) from campaign_performance").fetchone() == (
            len(bank),
            bank.y.mean(),
        )


def test_exports():
    for name, cols in {
        **TABLES,
        "model_metrics": "model period roc_auc f1 precision recall",
    }.items():
        assert set(cols.split()) <= set(pd.read_csv(BI / (name + ".csv"), nrows=1))
