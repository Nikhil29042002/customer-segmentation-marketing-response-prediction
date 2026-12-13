import numpy as np
import pandas as pd

from .config import BI, MET
from .utils import ratio
from .visualization import plt, save, sns


def economics(n: int, hits: float, baseline: float, cost: float, value: float) -> dict:
    rate = ratio(hits, n)
    spend = n * cost
    profit = hits * value - spend
    return dict(
        targeted=n,
        conversions=hits,
        rate=rate,
        cost=spend,
        contribution=hits * value,
        profit=profit,
        cpa=ratio(spend, hits),
        roi_pct=100 * ratio(profit, spend),
        lift=ratio(rate, baseline),
        improvement_pct=100 * ratio(rate - baseline, baseline),
    )


def simulate(
    frame: pd.DataFrame, cost=2.0, value=100.0, fractions=(0.1, 0.2, 0.3, 0.5)
) -> pd.DataFrame:
    """Hypergeometric draws reproduce uniform random targeting without replacement."""
    rng = np.random.default_rng(42)
    rows = []
    shuffled = frame.sample(frac=1, random_state=42)
    for fraction in fractions:
        n = round(fraction * len(frame))
        hits = int(frame.y.sum())
        draws = rng.hypergeometric(hits, len(frame) - hits, n, size=1000)
        baseline = ratio(draws.mean(), n)
        for strategy, col in [
            ("Random", None),
            ("Model", "probability"),
            ("Segment", "training_rate"),
        ]:
            count = shuffled.nlargest(n, col).y.sum() if col else draws.mean()
            rows.append(
                dict(
                    strategy=strategy,
                    fraction=fraction,
                    random_low=ratio(np.quantile(draws, 0.025), n),
                    random_high=ratio(np.quantile(draws, 0.975), n),
                    **economics(n, count, baseline, cost, value),
                )
            )
    return pd.DataFrame(rows)


def campaign(pred, segments, cost, value):
    f = pred.merge(segments, on="record_id", validate="1:1")
    result = simulate(f, cost, value)
    result.to_csv(BI / "marketing_simulation.csv", index=False)
    pd.concat(
        [
            simulate(f, c, v).assign(unit_cost=c, unit_value=v)
            for c in [cost * 0.5, cost, cost * 2]
            for v in [value * 0.5, value, value * 2]
        ]
    ).to_csv(MET / "sensitivity.csv", index=False)
    for col, title in [
        ("roi_pct", "Estimated ROI (%)"),
        ("rate", "Subscription share"),
    ]:
        sns.barplot(data=result, x="fraction", y=col, hue="strategy")
        save(col, title + " by simulated reach")
    for lift in [True, False]:
        for field in ["probability", "training_rate"]:
            y = (
                f.sample(frac=1, random_state=42)
                .sort_values(field, ascending=False, kind="stable")
                .y
            )
            x = np.arange(1, len(y) + 1) / len(y)
            gains = y.cumsum() / max(y.sum(), 1)
            plt.plot(x, gains / x if lift else gains, label=field)
        plt.plot(x, np.ones_like(x) if lift else x, "--", label="Random expectation")
        plt.xlabel("Fraction contacted")
        plt.legend()
        save(
            "lift" if lift else "gains",
            "Lift over population" if lift else "Share of subscriptions captured",
        )
    return result
