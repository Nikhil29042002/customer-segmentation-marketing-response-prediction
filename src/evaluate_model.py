import numpy as np
from sklearn import metrics as m

from .utils import ratio
from .visualization import save


def threshold(y, p) -> float:
    precision, recall, t = m.precision_recall_curve(y, p)
    return float(
        t[np.argmax(2 * precision[:-1] * recall[:-1] / (precision[:-1] + recall[:-1] + 1e-12))]
    )


def evaluate(y, p, t: float) -> dict:
    pred = p >= t
    ranked = np.asarray(y)[np.argsort(-p, kind="stable")]
    return dict(
        accuracy=m.accuracy_score(y, pred),
        precision=m.precision_score(y, pred, zero_division=0),
        recall=m.recall_score(y, pred, zero_division=0),
        f1=m.f1_score(y, pred, zero_division=0),
        roc_auc=m.roc_auc_score(y, p),
        average_precision=m.average_precision_score(y, p),
        log_loss=m.log_loss(y, p),
        brier=m.brier_score_loss(y, p),
        lift10=ratio(ranked[: round(len(y) * 0.1)].mean(), y.mean()),
        lift20=ratio(ranked[: round(len(y) * 0.2)].mean(), y.mean()),
        threshold=t,
    )


def curves(y, p, t) -> None:
    for display, name, title in [
        (m.RocCurveDisplay, "roc", "Test ROC"),
        (m.PrecisionRecallDisplay, "pr", "Test precision and recall"),
        (m.ConfusionMatrixDisplay, "confusion", "Test classifications"),
    ]:
        display.from_predictions(y, p >= t if name == "confusion" else p)
        save(name, title)
