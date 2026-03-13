import pandas as pd


def compute_momentum(price_df: pd.DataFrame, window: int = 252) -> pd.DataFrame:
    momentum = price_df.pct_change(window, fill_method=None)
    return momentum