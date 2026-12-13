import pandas as pd

from prepare import FIELDS

from .config import MET
from .utils import write_json


def clean(path) -> pd.DataFrame:
    d = pd.read_csv(path, sep=";")
    if d.shape != (45211, 17) or list(d) != FIELDS or set(d.y) != {"yes", "no"}:
        raise ValueError("Unexpected bank-full schema or target")
    nums = "age balance day duration campaign pdays previous".split()
    if set(d.select_dtypes("integer")) != set(nums) or not all(
        pd.api.types.is_string_dtype(d[c]) for c in set(d) - set(nums)
    ):
        raise TypeError("Invalid column types")
    q = d[nums].quantile([0.25, 0.75])
    span = 1.5 * (q.loc[0.75] - q.loc[0.25])
    report = dict(
        original=len(d),
        duplicates=int(d.duplicated().sum()),
        missing=d.isna().sum().to_dict(),
        negative_balances=int((d.balance < 0).sum()),
        target=d.y.value_counts().to_dict(),
        iqr_flags=((d[nums] < q.loc[0.25] - span) | (d[nums] > q.loc[0.75] + span))
        .sum()
        .to_dict(),
    )
    for c in d.select_dtypes("object"):
        d[c] = d[c].str.strip().str.lower().fillna("unknown")
    d.y = d.y.map({"yes": 1, "no": 0})
    d.insert(0, "record_id", d.index + 1)
    report.update(
        processed=len(d),
        unknown=d.eq("unknown").sum().to_dict(),
        decisions="Keep repeated rows without customer keys, negative balances, unknown levels and IQR extremes. Map no prior contact to a separate flag and zero elapsed days.",
    )
    write_json(MET / "quality.json", report)
    return d
