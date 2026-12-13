"""Rebuild the campaign analysis from the pinned bank archive."""

import os

for key in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"]:
    os.environ[key] = "2"
import argparse
import logging

from src.config import DATA, folders
from src.data_cleaning import clean
from src.download_data import obtain
from src.eda import explore
from src.feature_engineering import engineer
from src.marketing_simulation import campaign
from src.segmentation import segment
from src.train_model import train


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    logging.getLogger("matplotlib").setLevel(logging.WARNING)
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--quick", action="store_true")
    mode.add_argument("--full", action="store_true")
    parser.add_argument("--cost", type=float, default=2.0)
    parser.add_argument("--value", type=float, default=100.0)
    args = parser.parse_args()
    if not (0 < args.cost < float("inf") and 0 <= args.value < float("inf")):
        parser.error("Use positive cost and nonnegative value")
    folders()
    d = engineer(clean(obtain()))
    d.to_csv(DATA / "bank.csv", index=False)
    logging.info("Profiling five segments")
    segments = segment(d, args.quick)
    pred = train(d, args.quick)
    sim = campaign(pred, segments, args.cost, args.value)
    explore(d)
    from src.database import build
    from src.reporting import report

    count = build(d, segments, pred, sim)
    report(sim, count, args)
    logging.info("Complete: %d SQL analyses", count)


if __name__ == "__main__":
    main()
