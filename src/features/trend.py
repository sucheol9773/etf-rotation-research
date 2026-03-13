import pandas as pd


def compute_trend(price_df: pd.DataFrame, window: int = 200) -> pd.DataFrame:
    ma = price_df.rolling(window).mean()
    trend = price_df / ma - 1
    return trend