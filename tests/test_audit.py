"""Cross-check model provenance, exported results and live dashboard widgets."""

import json
import sqlite3

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from streamlit.testing.v1 import AppTest

from src.config import BI, DB, FEATURES, INS, MET, MODELS, ROOT
from src.predict import score
from src.train_model import split


def test_preprocessing_training_only(bank):
    train, _, _ = split(bank)
    for model in ["best_model", "clusters"]:
        enc = joblib.load(MODELS / (model + ".joblib"))[0]
        numeric, categorical = enc.transformers_[:2]
        assert set(enc.feature_names_in_) <= set(
            FEATURES
            + ["previously_contacted", "days_since_previous_contact", "total_loan_types"]
        )
        assert numeric[1].n_samples_seen_ == len(train)
        np.testing.assert_allclose(numeric[1].mean_, train[numeric[2]].mean())
        np.testing.assert_allclose(numeric[1].var_, train[numeric[2]].var(ddof=0))
        for c, levels in zip(categorical[2], categorical[1].categories_, strict=True):
            assert set(levels) == set(train[c])
    assert joblib.load(MODELS / "pca.joblib").n_samples_ == len(train)


def test_training_only_priorities(bank):
    train, _, _ = split(bank)
    expected = (
        train.merge(pd.read_csv(BI / "customer_segments.csv"), on="record_id")
        .groupby("segment")
        .y.mean()
    )
    actual = pd.read_csv(BI / "cluster_profiles.csv").set_index("segment").training_rate
    np.testing.assert_allclose(actual, expected)


def test_test_metrics(bank):
    a, b, c = split(bank)
    p = pd.read_csv(BI / "customer_predictions.csv")
    assert list(p.record_id) == list(c.record_id)
    assert not set(p.record_id) & set(pd.concat([a, b]).record_id)
    assert list(p.y) == list(c.y)
    m = json.loads((MET / "model_metrics.json").read_text())
    assert np.array_equal(p.predicted, p.probability >= m["threshold"])
    for key, fn in [
        ("roc_auc", roc_auc_score),
        ("accuracy", accuracy_score),
        ("precision", precision_score),
        ("recall", recall_score),
        ("f1", f1_score),
    ]:
        assert np.isclose(fn(p.y, p.probability if key == "roc_auc" else p.predicted), m[key])


def test_sql_replay():
    count = 0
    with sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True) as conn:
        for file in (ROOT / "sql").glob("*.sql"):
            if file.stem == "schema":
                continue
            for i, sql in enumerate(file.read_text().split(";"), 1):
                if not sql.strip():
                    continue
                actual = pd.read_sql_query(sql, conn)
                expected = pd.read_csv(INS / f"{file.stem}_{i:02}.csv", keep_default_na=False)
                pd.testing.assert_frame_equal(actual, expected, check_dtype=False)
                count += 1
    assert count == 29


def test_upload_and_budget(bank):
    app = AppTest.from_file(str(ROOT / "dashboard/app.py"), default_timeout=60).run()
    app.radio[0].set_value("Customer Response Prediction").run()
    sample = bank[FEATURES].tail(5)
    app.file_uploader[0].upload(
        "profiles.csv", sample.to_csv(index=False).encode(), "text/csv"
    ).run()
    assert not app.exception and not app.error
    np.testing.assert_allclose(app.dataframe[0].value.probability, score(sample).probability)
    app.file_uploader[0].clear().run()
    app.file_uploader[0].upload("invalid.csv", b"age\n30\n", "text/csv").run()
    assert app.error and not app.exception
    app.radio[0].set_value("Marketing ROI Simulator").run()
    app.number_input[2].set_value(400.0).run()
    assert app.dataframe[0].value.targeted.eq(200).all()
