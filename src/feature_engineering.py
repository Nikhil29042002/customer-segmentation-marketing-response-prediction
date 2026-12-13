import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .config import CAT, MONTHS


def engineer(d: pd.DataFrame) -> pd.DataFrame:
    d = d.copy()
    d["age_group"] = pd.cut(
        d.age,
        [0, 29, 39, 49, 59, 120],
        labels=["<30", "30-39", "40-49", "50-59", "60+"],
    ).astype(str)
    d["balance_category"] = pd.cut(
        d.balance,
        [-float("inf"), -1, 999, 4999, float("inf")],
        labels=["Negative", "0-999", "1000-4999", "5000+"],
    ).astype(str)
    d["has_personal_loan"] = d.loan.eq("yes").astype(int)
    d["has_housing_loan"] = d.housing.eq("yes").astype(int)
    d["total_loan_types"] = d.has_personal_loan + d.has_housing_loan
    d["financial_obligation_category"] = d.total_loan_types.map(
        {0: "No loans", 1: "One", 2: "Both"}
    )
    d["previously_contacted"] = d.pdays.ne(-1).astype(int)
    d["previous_campaign_success"] = d.poutcome.eq("success").astype(int)
    d["days_since_previous_contact"] = d.pdays.clip(lower=0)
    if "campaign" in d:
        d["campaign_contact_group"] = pd.cut(
            d.campaign, [0, 1, 3, 6, float("inf")], labels=["1", "2-3", "4-6", "7+"]
        ).astype(str)
        d["month_number"] = d.month.map(dict(zip(MONTHS, range(1, 13))))
    return d


def encoder(cluster=False) -> ColumnTransformer:
    """Explicit allowlist. No identifiers or current campaign fields."""
    nums = (
        ["age", "balance", "previously_contacted"]
        if cluster
        else [
            "age",
            "balance",
            "previous",
            "previously_contacted",
            "days_since_previous_contact",
            "total_loan_types",
        ]
    )
    return ColumnTransformer(
        [
            ("numeric", StandardScaler(), nums),
            (
                "category",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                CAT,
            ),
        ],
        verbose_feature_names_out=False,
    )
