import logging

import joblib
import pandas as pd
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, roc_auc_score
from sklearn.model_selection import (
    RandomizedSearchCV,
    TimeSeriesSplit,
    train_test_split,
)
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

from .config import BI, MET, MODELS
from .evaluate_model import curves, evaluate, threshold
from .feature_engineering import encoder
from .utils import write_json


def split(d):
    return (
        d.iloc[: int(0.7 * len(d))],
        d.iloc[int(0.7 * len(d)) : int(0.85 * len(d))],
        d.iloc[int(0.85 * len(d)) :],
    )


def train(d: pd.DataFrame, quick: bool) -> pd.DataFrame:
    """Select on validation only. The random benchmark uses the development period."""
    a, b, c = split(d)
    pd.DataFrame(
        [
            dict(
                split=s,
                n=len(f),
                rate=f.y.mean(),
                first=f.record_id.min(),
                last=f.record_id.max(),
            )
            for s, f in zip(["train", "validation", "test"], [a, b, c])
        ]
    ).to_csv(MET / "splits.csv", index=False)
    dev = pd.concat([a, b])
    r, h = train_test_split(dev, test_size=0.2, stratify=dev.y, random_state=42)
    cols = sum([list(x[2]) for x in encoder().transformers], [])
    n = 15 if quick else 120
    candidates = dict(
        Dummy=DummyClassifier(),
        Logistic=LogisticRegression(class_weight="balanced", max_iter=500),
        Tree=DecisionTreeClassifier(max_depth=6, min_samples_leaf=40, class_weight="balanced"),
        Forest=RandomForestClassifier(
            n_estimators=n, min_samples_leaf=15, class_weight="balanced", n_jobs=2
        ),
        GradientBoosting=GradientBoostingClassifier(n_estimators=n),
        XGBoost=XGBClassifier(
            n_estimators=n, n_jobs=2, eval_metric="logloss", tree_method="hist"
        ),
    )
    rows = []
    best = -1
    for name, clf in candidates.items():
        logging.info("Fitting %s", name)
        pipe = Pipeline([("encode", encoder()), ("model", clf.set_params(random_state=42))])
        if name == "XGBoost":
            search = RandomizedSearchCV(
                pipe,
                {
                    "model__max_depth": [2, 3, 5, 7],
                    "model__learning_rate": [0.03, 0.08, 0.15],
                    "model__min_child_weight": [2, 10, 30],
                },
                n_iter=2 if quick else 8,
                cv=TimeSeriesSplit(3),
                scoring="roc_auc",
                random_state=42,
                error_score="raise",
            )
            search.fit(a[cols], a.y)
            pd.DataFrame(search.cv_results_).to_csv(MET / "search.csv", index=False)
            pipe = search.best_estimator_
        else:
            pipe.fit(a[cols], a.y)
        p = pipe.predict_proba(b[cols])[:, 1]
        t = threshold(b.y, p)
        scores = evaluate(b.y, p, t)
        train_auc = roc_auc_score(a.y, pipe.predict_proba(a[cols])[:, 1])
        rows.append(
            dict(
                model=name,
                train_auc=train_auc,
                gap=train_auc - scores["roc_auc"],
                **scores,
            )
        )
        if scores["roc_auc"] > best:
            best, winner, chosen, cut = scores["roc_auc"], pipe, name, t
    table = pd.DataFrame(rows).sort_values("roc_auc", ascending=False)
    table.to_csv(MET / "model_comparison.csv", index=False)
    # Independent fixed defaults avoid carrying tuned parameters across random folds.
    benchmark = []
    for name, clf in candidates.items():
        alt = Pipeline([("encode", encoder()), ("model", clone(clf))]).fit(r[cols], r.y)
        benchmark.append(
            dict(model=name, **evaluate(h.y, alt.predict_proba(h[cols])[:, 1], 0.5))
        )
    pd.DataFrame(benchmark).to_csv(MET / "random_development.csv", index=False)
    imp = permutation_importance(
        winner,
        b[cols],
        b.y,
        scoring="roc_auc",
        random_state=42,
        n_repeats=2 if quick else 5,
    )
    importance = pd.DataFrame(
        dict(feature=cols, auc_drop=imp.importances_mean, std=imp.importances_std)
    ).sort_values("auc_drop", ascending=False)
    for path in [BI, MET]:
        importance.to_csv(path / "feature_importance.csv", index=False)
    est = winner[-1]
    if hasattr(est, "feature_importances_") or hasattr(est, "coef_"):
        weights = (
            est.feature_importances_ if hasattr(est, "feature_importances_") else est.coef_[0]
        )
        pd.DataFrame(dict(feature=winner[0].get_feature_names_out(), weight=weights)).to_csv(
            MET / "encoded_weights.csv", index=False
        )
    joblib.dump(winner, MODELS / "best_model.joblib")
    p = winner.predict_proba(c[cols])[:, 1]
    result = dict(model=chosen, **evaluate(c.y, p, cut))
    write_json(
        MET / "model_metrics.json",
        dict(
            **result,
            confusion=confusion_matrix(c.y, p >= cut).tolist(),
            auc_goal=bool(result["roc_auc"] >= 0.85),
        ),
    )
    pd.concat(
        [
            table.assign(period="Validation"),
            pd.DataFrame([result]).assign(period="Test"),
        ]
    ).to_csv(BI / "model_metrics.csv", index=False)
    curves(c.y, p, cut)
    pred = c[["record_id", "y"]].assign(probability=p, predicted=(p >= cut).astype(int))
    pred["decile"] = pd.qcut((-pred.probability).rank(method="first"), 10, labels=False) + 1
    pred.to_csv(BI / "customer_predictions.csv", index=False)
    return pred
