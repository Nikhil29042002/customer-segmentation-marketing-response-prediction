import joblib
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import (
    calinski_harabasz_score,
    davies_bouldin_score,
    silhouette_score,
)
from sklearn.pipeline import Pipeline

from .config import BI, MET, MODELS
from .feature_engineering import encoder
from .visualization import plt, save, sns


def segment(d: pd.DataFrame, quick: bool) -> pd.DataFrame:
    a = d.iloc[: int(0.7 * len(d))]
    enc = encoder(True)
    fields = sum([list(t[2]) for t in enc.transformers], [])
    x = enc.fit_transform(a[fields])
    pca = PCA(random_state=42).fit(x)
    joblib.dump(pca, MODELS / "pca.joblib")
    pd.DataFrame(
        dict(
            variance=pca.explained_variance_ratio_,
            cumulative=pca.explained_variance_ratio_.cumsum(),
        )
    ).to_csv(MET / "pca.csv", index=False)
    rows = []
    for k in range(2, 11):
        km = KMeans(k, random_state=42, n_init=2 if quick else 10).fit(x)
        rows.append(
            dict(
                k=k,
                inertia=km.inertia_,
                silhouette=silhouette_score(
                    x, km.labels_, sample_size=800 if quick else 3000, random_state=42
                ),
                davies=davies_bouldin_score(x, km.labels_),
                calinski=calinski_harabasz_score(x, km.labels_),
            )
        )
        if k == 5:
            pipe = Pipeline([("encode", enc), ("cluster", km)])
    joblib.dump(pipe, MODELS / "clusters.joblib")
    comparison = pd.DataFrame(rows)
    comparison.to_csv(MET / "clusters.csv", index=False)
    for col in ["silhouette", "inertia"]:
        comparison.plot("k", col, marker="o")
        save(col, "Training clusters by " + col)
    labels = pipe.predict(d)
    base = d.assign(segment=labels)
    train = base.iloc[: len(a)]
    names = {}
    actions = {}
    for i, g in train.groupby("segment"):
        names[i] = (
            "Prior contacts"
            if g.previously_contacted.mean() > 0.5
            else "Higher balances"
            if g.balance.mean() > 2 * a.balance.mean()
            else "Housing borrowers"
            if g.housing.eq("yes").mean() > 0.9
            else "Younger, no housing loan"
            if g.housing.eq("yes").mean() < 0.1
            else "Older, mixed housing status"
        )
        actions[i] = (
            "Test a follow-up message"
            if g.previously_contacted.mean() > 0.5
            else "Test deposit term comparisons"
            if g.balance.mean() > a.balance.mean()
            else "Offer a low-minimum savings explanation"
            if g.housing.eq("yes").mean() > 0.5
            else "Test an introductory savings guide"
        )
    profiles = base.groupby("segment").agg(
        records=("y", "size"),
        age=("age", "mean"),
        balance=("balance", "mean"),
        personal=("has_personal_loan", "mean"),
        housing=("has_housing_loan", "mean"),
        prior_contact=("previously_contacted", "mean"),
        prior_success=("previous_campaign_success", "mean"),
        conversion=("y", "mean"),
    )
    profiles["share"] = profiles.records / len(d)
    profiles["name"] = profiles.index.map(names)
    profiles["action"] = profiles.index.map(actions)
    profiles["training_rate"] = train.groupby("segment").y.mean()
    profiles.to_csv(BI / "cluster_profiles.csv")
    assignments = base[["record_id", "segment"]].assign(name=base.segment.map(names))
    assignments.to_csv(BI / "customer_segments.csv", index=False)
    profiles.records.plot.bar(rot=0)
    save("sizes", "Records per segment")
    z = profiles[
        [
            "age",
            "balance",
            "personal",
            "housing",
            "prior_contact",
            "prior_success",
            "conversion",
        ]
    ]
    sns.heatmap((z - z.mean()) / z.std(), annot=True, fmt=".1f", cmap="vlag", center=0)
    save("profiles", "Segment averages in standard deviations")
    coords = pca.transform(x)
    plt.scatter(*coords[::4, :2].T, c=labels[: len(a) : 4], s=4, cmap="viridis", alpha=0.5)
    plt.xlabel("PC1")
    plt.ylabel("PC2")
    save(
        "pca",
        f"Training projection | {pca.explained_variance_ratio_[:2].sum():.1%} variance",
    )
    return assignments.assign(training_rate=base.segment.map(profiles.training_rate))
