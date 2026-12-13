import joblib
import numpy as np
import pandas as pd

from .config import BI, CAT, FEATURES, MODELS, NUM
from .feature_engineering import engineer


def score(data: pd.DataFrame) -> pd.DataFrame:
    """Validate pre-campaign input and score in original row order."""
    if data.empty or set(FEATURES) - set(data):
        raise ValueError("Supply at least one row and all profile fields.")
    x = data[FEATURES].copy()
    if x.isna().any().any():
        raise ValueError("Missing values. Use unknown for unavailable categories.")
    for c in NUM:
        v = pd.to_numeric(x[c], errors="raise")
        if not (np.isfinite(v) & (v % 1 == 0) & (v.abs() < 1e12)).all():
            raise ValueError("Provide finite integer values.")
        x[c] = v
    for c in CAT:
        x[c] = x[c].astype(str).str.lower().str.strip()
        if x[c].eq("").any():
            raise ValueError("Blank category")
    for c in ["housing", "loan", "default"]:
        if not x[c].isin(["yes", "no", "unknown"]).all():
            raise ValueError("Use yes, no or unknown for loan/default fields.")
    if not x.age.between(18, 120).all() or x.previous.min() < 0 or x.pdays.min() < -1:
        raise ValueError("Check age, previous count and elapsed days.")
    if ((x.previous == 0) != (x.pdays == -1)).any():
        raise ValueError("Use pdays=-1 exactly when previous=0.")
    f = engineer(x)
    model = joblib.load(MODELS / "best_model.joblib")
    clusters = joblib.load(MODELS / "clusters.joblib")
    profiles = pd.read_csv(BI / "cluster_profiles.csv").set_index("segment")
    result = pd.DataFrame(
        {
            "probability": model.predict_proba(f[model.feature_names_in_])[:, 1],
            "segment": clusters.predict(f),
        }
    )
    return result.join(profiles[["name", "action"]], on="segment")
