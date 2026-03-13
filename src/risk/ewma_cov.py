import numpy as np
import pandas as pd


def ewma_covariance(
    returns_df: pd.DataFrame,
    span: int = 60,
    min_valid_ratio: float = 0.8,
) -> dict:
    cov_matrices = {}

    clean_returns = returns_df.replace([np.inf, -np.inf], np.nan)

    for date in clean_returns.index:
        data = clean_returns.loc[:date].copy()

        valid_ratio = data.notna().mean()
        keep_cols = valid_ratio[valid_ratio >= min_valid_ratio].index.tolist()
        data = data[keep_cols]

        data = data.dropna(axis=0, how="any")

        if len(data) < 30:
            continue
        if data.shape[1] < 2:
            continue

        ewma_data = data.ewm(span=span).mean()
        cov = ewma_data.cov()

        cov_matrices[date] = cov

    return cov_matrices