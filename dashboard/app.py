"""Local, read-only campaign explorer."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import plotly.express as px
import streamlit as st

from src.config import BI, FEATURES, NUM
from src.marketing_simulation import simulate
from src.predict import score

st.set_page_config(page_title="Campaign analytics", layout="wide")
st.markdown(
    '<style>[data-testid="stMetric"]{border-top:4px solid #0c928e;padding:12px;background:#eef7fa;color:#132d4c;border-radius:8px}</style>',
    unsafe_allow_html=True,
)
pages = [
    "Executive Overview",
    "Exploratory Data Analysis",
    "Customer Segmentation",
    "Model Performance",
    "Customer Response Prediction",
    "Marketing ROI Simulator",
]
st.sidebar.title("Bank marketing")
page = st.sidebar.radio("Workspace", pages)
st.title(page)


def read(name):
    return pd.read_csv(BI / (name + ".csv"))


def chart(fig):
    st.plotly_chart(
        fig.update_layout(colorway=["#097d82", "#193758", "#e5a348"], template="plotly_white"),
        width="stretch",
    )


def download(d, name):
    st.download_button(
        "Download " + name, d.to_csv(index=False).encode(), name + ".csv", "text/csv"
    )


def cards(**items):
    for box, (key, v) in zip(st.columns(len(items)), items.items()):
        box.metric(key.replace("_", " "), v)


if not (BI / "customer_profiles.csv").exists():
    st.error("Run python main.py to build the dataset first.")
    st.stop()
d = (
    read("customer_profiles")
    .merge(read("campaign_performance"), on="record_id")
    .merge(read("customer_segments"), on="record_id")
)
profiles = read("cluster_profiles")
pred = read("customer_predictions")
if page in pages[:3]:
    for field in ["age_group", "job", "education", "month", "segment", "loan"]:
        choice = st.sidebar.multiselect(
            field.replace("_", " ").title(), sorted(d[field].unique().tolist())
        )
        if choice:
            d = d[d[field].isin(choice)]
    if d.empty:
        st.warning("Clear a filter to see records.")
        st.stop()
    cards(
        Records=f"{len(d):,}",
        Subscriptions=f"{d.y.sum():,}",
        Conversion=f"{d.y.mean():.2%}",
        Mean_balance=f"EUR {d.balance.mean():,.0f}",
    )
    if page == pages[0]:
        st.caption("Historical outcomes grouped by calendar month across years")
        chart(
            px.line(
                d.groupby("month_number", as_index=False).y.mean(),
                x="month_number",
                y="y",
                markers=True,
                labels={"y": "Conversion", "month_number": "Month"},
            )
        )
        chart(
            px.bar(
                d.groupby("contact", as_index=False).y.sum(),
                x="contact",
                y="y",
                labels={"y": "Subscriptions"},
            )
        )
    elif page == pages[1]:
        col = st.selectbox(
            "Compare response by",
            [
                "job",
                "loan",
                "balance_category",
                "contact",
                "age_group",
                "education",
                "campaign_contact_group",
                "poutcome",
            ],
        )
        chart(
            px.bar(
                d.groupby(col).y.agg(["size", "mean"]).reset_index(),
                x=col,
                y="mean",
                hover_data=["size"],
                labels={"mean": "Conversion"},
            )
        )
        chart(px.histogram(d, x="age", color="housing"))
    else:
        summary = (
            d.groupby(["segment", "name"])
            .agg(
                records=("y", "size"),
                conversion=("y", "mean"),
                balance=("balance", "mean"),
            )
            .reset_index()
            .merge(profiles[["segment", "action"]])
        )
        chart(
            px.bar(
                summary,
                x="name",
                y="records",
                color="conversion",
                color_continuous_scale="Teal",
            )
        )
        st.dataframe(summary, hide_index=True)
    download(d, "filtered_records")
elif page == pages[3]:
    metrics = read("model_metrics")
    m = metrics.query("period=='Test'").iloc[0]
    st.caption("Chronological test | " + m.model)
    cards(**{k: f"{m[k]:.3f}" for k in ["roc_auc", "precision", "recall", "f1"]})
    chart(
        px.bar(
            metrics.query("period=='Validation'"),
            x="model",
            y="roc_auc",
            title="Validation ranking",
        )
    )
    chart(px.histogram(pred, x="probability", color=pred.y.astype(str)))
    chart(
        px.bar(
            read("feature_importance"),
            x="auc_drop",
            y="feature",
            orientation="h",
            title="Validation permutation importance",
        )
    )
    download(metrics, "model_metrics")
elif page == pages[4]:
    st.caption(
        "Pre-campaign scores are estimates. Use previous=0 and pdays=-1 for no past contact."
    )
    with st.form("profile"):
        inputs = {}
        boxes = st.columns(3)
        for i, c in enumerate(FEATURES):
            box = boxes[i % 3]
            inputs[c] = (
                box.number_input(
                    c,
                    value={"age": 40, "balance": 500, "previous": 0, "pdays": -1}[c],
                    step=1,
                )
                if c in NUM
                else box.selectbox(c, sorted(d[c].unique()))
            )
        submitted = st.form_submit_button("Estimate response")
    if submitted:
        try:
            row = score(pd.DataFrame([inputs])).iloc[0]
            cards(
                Subscription_probability=f"{row.probability:.2%}",
                Segment=int(row.segment),
            )
            st.info(row["name"] + " | " + row.action)
        except (ValueError, TypeError) as e:
            st.error(str(e))
    download(d[FEATURES].head(5), "batch_template")
    upload = st.file_uploader("Batch profiles (comma-separated CSV)", type="csv")
    if upload:
        try:
            result = score(pd.read_csv(upload))
            result.insert(0, "input_row", result.index + 1)
            st.dataframe(result.head(100))
            download(result, "batch_scores")
        except (ValueError, TypeError, OverflowError) as e:
            st.error(str(e))
else:
    st.caption(
        "Hypothetical economics on the chronological test cohort. No causal uplift is inferred."
    )
    cost = st.number_input("EUR per contact", min_value=0.01, value=2.0)
    benefit = st.number_input("EUR per subscription", min_value=0.0, value=100.0)
    budget = st.number_input("Contact budget (EUR)", min_value=0.0, value=2700.0)
    n = min(len(pred), int(budget / cost))
    if n < 1:
        st.warning("Budget must cover a contact.")
        st.stop()
    cohort = pred.merge(read("customer_segments")).merge(profiles[["segment", "training_rate"]])
    results = simulate(cohort, cost, benefit, [n / len(pred)])
    row = results.iloc[1]
    cards(
        Contacts=n,
        Model_conversion=f"{row.rate:.1%}",
        Estimated_profit=f"EUR {row.profit:,.0f}",
        ROI=f"{row.roi_pct:.1f}%",
    )
    chart(px.bar(results, x="strategy", y="profit", color="strategy"))
    st.dataframe(results, hide_index=True)
    download(results, "simulation")
