import json

import joblib
import numpy as np
import pandas as pd
import pytest

from src.config import BI, MET, MODELS
from src.predict import score
from src.train_model import split


def test_order(bank):
    a, b, c = split(bank)
    assert a.index.max() < b.index.min() <= b.index.max() < c.index.min()


def test_leakage():
    for name in ["best_model", "clusters"]:
        pipe = joblib.load(MODELS / (name + ".joblib"))
        assert not set(sum([list(t[2]) for t in pipe[0].transformers], [])) & set(
            "duration y record_id day month campaign contact campaign_contact_group month_number".split()
        )


def test_batch(tiny):
    assert len(score(tiny)) == 2


def test_prob(tiny):
    assert score(tiny).probability.between(0, 1).all()


def test_invalid(tiny):
    with pytest.raises(ValueError):
        score(tiny.assign(age=-1))


def test_reload(bank):
    p = pd.read_csv(BI / "customer_predictions.csv")
    np.testing.assert_allclose(score(bank.tail(20)).probability, p.tail(20).probability)


def test_model_selection():
    table = pd.read_csv(MET / "model_comparison.csv")
    assert (
        len(table) == 6
        and table.iloc[0].model == json.loads((MET / "model_metrics.json").read_text())["model"]
    )


def test_repeat(tiny):
    pd.testing.assert_frame_equal(score(tiny), score(tiny))
