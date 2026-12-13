import joblib
import pandas as pd

from src.config import BI, MET, MODELS


def test_five():
    assert pd.read_csv(BI / "customer_segments.csv").segment.nunique() == 5


def test_totals():
    assert pd.read_csv(BI / "cluster_profiles.csv").records.sum() == 45211


def test_k():
    assert list(pd.read_csv(MET / "clusters.csv").k) == list(range(2, 11))


def test_cluster_reload(bank):
    pipe = joblib.load(MODELS / "clusters.joblib")
    assert (pipe.predict(bank) == pd.read_csv(BI / "customer_segments.csv").segment).all()


def test_pca():
    assert abs(joblib.load(MODELS / "pca.joblib").explained_variance_ratio_.sum() - 1) < 1e-8
