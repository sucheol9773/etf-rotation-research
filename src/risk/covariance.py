import numpy as np
import pandas as pd


def sample_covariance(
    returns_df: pd.DataFrame,
    window: int = 252,
    min_valid_ratio: float = 0.8,
) -> dict:
    cov_matrices = {}

    for date in returns_df.index[window:]:
        data = returns_df.loc[:date].tail(window).copy()

        data = data.replace([np.inf, -np.inf], np.nan)

        valid_ratio = data.notna().mean()
        keep_cols = valid_ratio[valid_ratio >= min_valid_ratio].index.tolist()
        data = data[keep_cols]

        data = data.dropna(axis=0, how="any")

        if len(data) < 30:
            continue
        if data.shape[1] < 2:
            continue

        cov = data.cov()
        cov_matrices[date] = cov

    return cov_matrices