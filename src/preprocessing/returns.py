import numpy as np
import pandas as pd


def compute_returns(price_df: pd.DataFrame) -> pd.DataFrame:
    returns = price_df.pct_change(fill_method=None)

    returns = returns.replace([np.inf, -np.inf], np.nan)
    returns = returns.dropna(axis=0, how="all")
    returns = returns.dropna(axis=1, how="all")

    return returns