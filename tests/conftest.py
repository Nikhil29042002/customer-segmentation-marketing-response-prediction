import pandas as pd
import pytest

from src.config import DATA


@pytest.fixture(scope="session")
def bank():
    return pd.read_csv(DATA / "bank.csv")


@pytest.fixture
def tiny():
    return pd.DataFrame(
        dict(
            age=[25, 66],
            job=["student", "retired"],
            balance=[-10, 5000],
            loan=["yes", "no"],
            housing=["yes", "no"],
            pdays=[-1, 50],
            poutcome=["unknown", "success"],
            previous=[0, 1],
            marital=["single", "married"],
            education=["secondary", "tertiary"],
            default=["no", "no"],
        )
    )
