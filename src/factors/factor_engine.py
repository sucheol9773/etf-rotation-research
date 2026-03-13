import pandas as pd
from pathlib import Path

from config.settings import PROCESSED_DATA_PATH
from src.utils.column_utils import flatten_ticker_columns


def run_factor_engine() -> None:

    base = Path(PROCESSED_DATA_PATH)

    mom_12m = pd.read_parquet(base / "features" / "momentum_12m.parquet")
    trend = pd.read_parquet(base / "features" / "trend.parquet")

    mom_12m = flatten_ticker_columns(mom_12m)
    trend = flatten_ticker_columns(trend)

    mom_12m_score = mom_12m.rank(axis=1, pct=True)
    trend_signal = (trend > 0).astype(float)

    # 12M momentum 단독
    composite = mom_12m_score.copy()

    factors_path = Path("data/factors")
    factors_path.mkdir(exist_ok=True)

    mom_12m_score.to_parquet(factors_path / "momentum_12m_score.parquet")
    trend_signal.to_parquet(factors_path / "trend_signal.parquet")
    composite.to_parquet(factors_path / "composite_factor.parquet")