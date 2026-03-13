import numpy as np
import pandas as pd
from pathlib import Path

from config.settings import PROCESSED_DATA_PATH

from src.risk.covariance import sample_covariance
from src.risk.ewma_cov import ewma_covariance
from src.risk.ledoit_wolf import ledoit_wolf_covariance


def run_risk_model():

    base = Path(PROCESSED_DATA_PATH)
    returns = pd.read_parquet(base / "returns" / "returns.parquet")

    # 1차 정리
    returns = returns.replace([np.inf, -np.inf], np.nan)

    # 전부 NaN인 열 제거
    returns = returns.dropna(axis=1, how="all")

    # 전체 데이터 기준으로 너무 결측 많은 열 제거
    valid_ratio = returns.notna().mean()
    returns = returns.loc[:, valid_ratio >= 0.5]

    if returns.empty:
        raise ValueError("No valid return data after cleaning.")

    sample_cov = sample_covariance(returns)
    ewma_cov = ewma_covariance(returns)
    lw_cov = ledoit_wolf_covariance(returns)

    cache_path = Path("data/cache")
    cache_path.mkdir(exist_ok=True)

    pd.to_pickle(sample_cov, cache_path / "sample_cov.pkl")
    pd.to_pickle(ewma_cov, cache_path / "ewma_cov.pkl")
    pd.to_pickle(lw_cov, cache_path / "lw_cov.pkl")