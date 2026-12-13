"""Run the development pipeline in an isolated checkout and verify repeatability."""

import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from src.config import ROOT


def test_quick_pipeline():
    with TemporaryDirectory(dir=ROOT) as folder:
        replay(Path(folder))


def replay(tmp_path):
    for name in ["prepare.py", "main.py", "bank+marketing.zip"]:
        shutil.copy(ROOT / name, tmp_path)
    for name in ["src", "sql"]:
        shutil.copytree(
            ROOT / name, tmp_path / name, ignore=shutil.ignore_patterns("__pycache__")
        )
    first = None
    for attempt in range(2):
        subprocess.run([sys.executable, "main.py", "--quick"], cwd=tmp_path, check=True)
        frame = pd.read_csv(tmp_path / "data/powerbi/customer_predictions.csv")
        if attempt:
            pd.testing.assert_frame_equal(first, frame)
        else:
            first = frame
