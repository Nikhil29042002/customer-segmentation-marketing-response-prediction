from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BI = ROOT / "data/powerbi"
DATA = ROOT / "data/processed"
FIG = ROOT / "reports/figures"
MET = ROOT / "reports/metrics"
INS = ROOT / "reports/business_insights"
MODELS = ROOT / "models"
DB = ROOT / "database/marketing.db"
FEATURES = (
    "age job marital education default balance housing loan pdays previous poutcome".split()
)
NUM = ["age", "balance", "pdays", "previous"]
CAT = [c for c in FEATURES if c not in NUM]
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()


def folders() -> None:
    for p in (BI, DATA, FIG, MET, INS, MODELS, DB.parent):
        p.mkdir(exist_ok=True, parents=True)
