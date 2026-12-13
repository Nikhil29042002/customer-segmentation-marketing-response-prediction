import pandas as pd
from sqlalchemy import create_engine

from .config import BI, DB, INS, ROOT

TABLES = {
    "customer_profiles": "record_id age job marital education default balance housing loan age_group balance_category has_personal_loan has_housing_loan total_loan_types financial_obligation_category",
    "campaign_performance": "record_id contact day month duration campaign pdays previous poutcome y previously_contacted previous_campaign_success days_since_previous_contact campaign_contact_group month_number",
    "customer_segments": "record_id segment name",
    "customer_predictions": "record_id probability predicted decile",
    "marketing_simulation": "strategy fraction random_low random_high targeted conversions rate cost contribution profit cpa roi_pct lift improvement_pct",
}


def build(d, segments, pred, sim) -> int:
    """Refresh related tables together and export every query result."""
    engine = create_engine("sqlite:///" + DB.as_posix())
    sql = ROOT / "sql"
    count = 0
    with engine.begin() as con:
        con.exec_driver_sql("PRAGMA foreign_keys=ON")
        con.exec_driver_sql("BEGIN IMMEDIATE")
        for stmt in (sql / "schema.sql").read_text().split(";"):
            if stmt.strip():
                con.exec_driver_sql(stmt)
        for name, frame in zip(TABLES, [d, d, segments, pred, sim]):
            part = frame[TABLES[name].split()]
            part.to_sql(name, con, index=False, if_exists="append", chunksize=2000)
            if name in ["customer_profiles", "campaign_performance"]:
                part.to_csv(BI / (name + ".csv"), index=False)
        if con.exec_driver_sql("PRAGMA foreign_key_check").fetchall():
            raise ValueError("Broken joins")
        for path in sorted(sql.glob("*.sql")):
            if path.stem == "schema":
                continue
            for i, stmt in enumerate(path.read_text().split(";"), 1):
                if not stmt.strip():
                    continue
                result = pd.read_sql_query(stmt, con)
                result.to_csv(INS / f"{path.stem}_{i:02}.csv", index=False)
                count += 1
    engine.dispose()
    return count
