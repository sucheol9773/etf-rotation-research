import numpy as np
import pandas as pd
from sklearn.covariance import LedoitWolf


def ledoit_wolf_covariance(
    returns_df: pd.DataFrame,
    min_obs: int = 60,
    min_valid_ratio: float = 0.8,
) -> dict:
    """
    날짜별 Ledoit-Wolf covariance 계산

    min_obs:
        최소 관측치 수

    min_valid_ratio:
        각 열(자산)이 해당 시점까지 얼마나 결측 없이 존재해야 하는지 비율
        예: 0.8이면 해당 시점까지 80% 이상 값이 있어야 유지
    """
    cov_matrices = {}

    for date in returns_df.index:
        data = returns_df.loc[:date].copy()

        if len(data) < min_obs:
            continue

        # inf 제거
        data = data.replace([np.inf, -np.inf], np.nan)

        # 결측이 너무 많은 열 제거
        valid_ratio = data.notna().mean()
        keep_cols = valid_ratio[valid_ratio >= min_valid_ratio].index.tolist()
        data = data[keep_cols]

        # 행 단위 결측 제거
        data = data.dropna(axis=0, how="any")

        # 최소 관측치, 최소 자산 수 확인
        if len(data) < min_obs:
            continue
        if data.shape[1] < 2:
            continue

        try:
            lw = LedoitWolf().fit(data)

            cov = pd.DataFrame(
                lw.covariance_,
                index=data.columns,
                columns=data.columns,
            )

            cov_matrices[date] = cov

        except Exception:
            continue

    return cov_matrices