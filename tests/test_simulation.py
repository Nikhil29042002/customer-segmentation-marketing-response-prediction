import pandas as pd

from src.config import BI
from src.marketing_simulation import economics, simulate


def test_rate():
    assert economics(10, 3, 0.1, 2, 100)["rate"] == 0.3


def test_roi():
    assert economics(10, 3, 0.1, 2, 100)["roi_pct"] == 1400


def test_lift():
    assert economics(10, 2, 0.1, 2, 100)["lift"] == 2


def test_improvement():
    assert economics(10, 2, 0.1, 2, 100)["improvement_pct"] == 100


def test_zero():
    assert all(v == 0 for v in economics(0, 0, 0, 0, 0).values())


def test_budgets():
    s = pd.read_csv(BI / "marketing_simulation.csv")
    assert len(s) == 12 and s.groupby("fraction").targeted.nunique().eq(1).all()


def test_replay():
    f = (
        pd.read_csv(BI / "customer_predictions.csv")
        .merge(pd.read_csv(BI / "customer_segments.csv"))
        .merge(pd.read_csv(BI / "cluster_profiles.csv")[["segment", "training_rate"]])
    )
    expected = pd.read_csv(BI / "marketing_simulation.csv")
    pd.testing.assert_frame_equal(simulate(f)[["rate", "lift"]], expected[["rate", "lift"]])
