import pandas as pd


def apply_turnover_control(weights_df: pd.DataFrame, max_turnover: float = 0.3) -> pd.DataFrame:

    adjusted_weights = weights_df.copy()

    prev_weights = weights_df.shift(1)

    turnover = (weights_df - prev_weights).abs().sum(axis=1)

    high_turnover = turnover > max_turnover

    adjusted_weights.loc[high_turnover] = prev_weights.loc[high_turnover]

    return adjusted_weights