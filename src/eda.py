import pandas as pd
import plotly.express as px
from scipy.stats import spearmanr

from .config import FIG, INS
from .visualization import plt, save, sns


def explore(d: pd.DataFrame) -> None:
    """Describe observed associations. All records are included."""
    for c in ["age", "balance", "campaign"]:
        sns.histplot(d, x=c, bins=50, log_scale=(False, True))
        save(c, c.title() + " distribution | logarithmic count")
    sns.boxplot(data=d, x="y", y="balance", showfliers=False)
    save("balance_box", "Balance by subscription | extreme points hidden")
    sns.heatmap(
        d[["age", "balance", "campaign", "previous", "duration", "y"]].corr(),
        annot=True,
        fmt=".2f",
        cmap="vlag",
        center=0,
    )
    save("correlation", "Descriptive Pearson correlations")
    summaries = []
    for col in [
        "age_group",
        "job",
        "education",
        "marital",
        "balance_category",
        "housing",
        "loan",
        "default",
        "campaign_contact_group",
        "contact",
        "month_number",
        "poutcome",
        "financial_obligation_category",
        "y",
    ]:
        g = d.groupby(col).y.agg(["size", "sum", "mean"])
        g.to_csv(INS / (col + ".csv"))
        if col == "month_number":
            g["mean"].plot(marker="o")
        elif col == "y":
            g["size"].plot.bar(rot=0)
        else:
            g["mean"].sort_values().plot.barh()
        plt.ylabel(
            "Records" if col == "y" else "Subscription share" if col == "month_number" else ""
        )
        save(
            "response_" + col,
            "Outcome counts"
            if col == "y"
            else "Subscription share by " + col.replace("_", " "),
        )
        if col != "y":
            summaries.append(
                "- "
                + col.replace("_", " ")
                + " — "
                + ", ".join(
                    f"{k} {r['mean']:.1%} (n={int(r['size'])})"
                    for k, r in g.sort_values("mean", ascending=False).iterrows()
                )
            )
    grid = d.pivot_table(
        index="age_group",
        columns="financial_obligation_category",
        values="y",
        aggfunc="mean",
    )
    sns.heatmap(grid, annot=True, fmt=".1%", cmap="GnBu")
    save("obligations", "Subscription by age and loan types")
    px.imshow(
        grid,
        text_auto=".1%",
        color_continuous_scale="Teal",
        title="Response by age and loan types",
    ).write_html(FIG / "interaction.html", include_plotlyjs=True)
    rho = spearmanr(d.balance, d.y).statistic
    (INS / "patterns.md").write_text(
        f"# Historical response patterns\n\nBalance rank correlation with response was {rho:.3f}. Compare the rates below with group sizes. Pilot offers among prior responders and compare with a randomized control. Calendar mix and contact intensity may reflect campaign selection.\n\n"
        + "\n".join(summaries),
        encoding="utf8",
    )
