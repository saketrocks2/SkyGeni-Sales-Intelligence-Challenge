import pandas as pd
from .config import DATA_PATH


def load_data():
    df = pd.read_csv(DATA_PATH)
    df["created_date"] = pd.to_datetime(df["created_date"])
    df["closed_date"] = pd.to_datetime(df["closed_date"])
    df["created_month"] = df["created_date"].dt.to_period("M").astype(str)
    df["created_quarter"] = df["created_date"].dt.to_period("Q").astype(str)
    df["closed_month"] = df["closed_date"].dt.to_period("M").astype(str)
    df["closed_quarter"] = df["closed_date"].dt.to_period("Q").astype(str)
    df["computed_cycle_days"] = (df["closed_date"] - df["created_date"]).dt.days
    return df
