import json

import pandas as pd

from .config import BI, MET, ROOT


def report(sim, count, args) -> None:
    """Write claims directly from measured outcomes."""
    out = ROOT / "reports"
    m = json.loads((MET / "model_metrics.json").read_text())
    q = json.loads((MET / "quality.json").read_text())
    k = pd.read_csv(MET / "clusters.csv").set_index("k")
    comp = pd.read_csv(MET / "model_comparison.csv")
    s = sim.query("strategy=='Model' and fraction==0.2").iloc[0]
    r = sim.query("strategy=='Random' and fraction==0.2").iloc[0]
    split = pd.read_csv(MET / "splits.csv")

    def write(name, text):
        (out / name).write_text(text, encoding="utf8")

    write(
        "model_card.md",
        f"""# Subscription propensity | {m["model"]}

{"Quick" if args.quick else "Full"} run. Rank records before outreach. Historical fields must be available at scoring. No call date, channel, contact count, duration, identifier or label enters the model. Assess fairness and calibration on a later campaign before deployment. Class weighting and changing prevalence can distort probabilities.

{split.to_markdown(index=False)}

## Validation selection by ROC-AUC

{comp.round(4).to_markdown(index=False)}

Gap is training minus validation AUC. A positive gap can reflect overfitting or drift. Negative gaps can reflect an easier later period. The largest gap was {comp.gap.max():.3f}. XGBoost uses expanding training windows. The secondary random benchmark uses development rows only and fixed defaults at 0.5.

## Locked chronological test

Validation F1 threshold {m["threshold"]:.4f}. Test ROC-AUC {m["roc_auc"]:.4f} (0.85 goal {"met" if m["auc_goal"] else "missed"}), average precision {m["average_precision"]:.4f}, precision {m["precision"]:.4f}, recall {m["recall"]:.4f}, F1 {m["f1"]:.4f}, Brier {m["brier"]:.4f}. Confusion matrix by actual class {m["confusion"]}. Permutation drops measure reliance, not causal effects.

![ROC](figures/roc.png)
![Precision and recall](figures/pr.png)
""",
    )
    write(
        "business_report.md",
        f"""# Campaign decision brief

The {q["processed"]:,} records contain {q["target"]["yes"]:,} subscriptions, {q["duplicates"]} exact duplicate rows and {q["negative_balances"]:,} negative balances. We retained all records. The database refresh executed {count} queries.

At 20% reach ({int(s.targeted)} contacts), model ranking selected {int(s.conversions)} historical subscribers ({s.rate:.2%}) versus {r.rate:.2%} for random targeting. The central 95% range of 1,000 random draws was {r.random_low:.2%} to {r.random_high:.2%}. Relative improvement was {s.improvement_pct:.2f}% (25% goal {"met" if s.improvement_pct >= 25 else "missed"}).

Assuming EUR {args.cost:g} per contact and EUR {args.value:g} per subscription gives EUR {s.profit:,.0f} net contribution and {s.roi_pct:.1f}% ROI. These hypothetical figures credit every observed conversion. Run a randomized holdout pilot to measure incremental returns before scaling.

{sim.round(4).to_markdown(index=False)}

## Segments

Five groups serve campaign planning. Training silhouette {k.loc[5, "silhouette"]:.4f} versus a peak of {k.silhouette.max():.4f} at k={k.silhouette.idxmax()}. {"Five maximized sampled silhouette." if k.silhouette.idxmax() == 5 else "Separation alone does not support choosing five."} Treat overlapping profiles as messaging hypotheses.

{pd.read_csv(BI / "cluster_profiles.csv").round(3).to_markdown(index=False)}

See [historical patterns](business_insights/patterns.md) and [model evaluation](model_card.md).
""",
    )
    write(
        "resume_bullets.md",
        f"""- Built a Python and SQLite pipeline for 45,211 bank marketing records with {count} SQL analyses and five K-Means segments.
- Compared six classifiers and measured {m["roc_auc"]:.3f} chronological test ROC-AUC with {m["model"]}.
- Simulated equal-budget outreach across four contact levels and measured {s.improvement_pct:.1f}% relative conversion improvement at 20% reach versus repeated random selection.
""",
    )
