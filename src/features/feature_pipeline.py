import pandas as pd
from pathlib import Path

from config.settings import PROCESSED_DATA_PATH

from src.features.momentum import compute_momentum
from src.features.volatility import compute_volatility
from src.features.trend import compute_trend
from src.features.beta import compute_beta
from src.utils.column_utils import flatten_ticker_columns


def run_feature_engineering():

    base = Path(PROCESSED_DATA_PATH)

    prices = pd.read_parquet(base / "prices" / "prices.parquet")
    returns = pd.read_parquet(base / "returns" / "returns.parquet")

    prices = flatten_ticker_columns(prices)
    returns = flatten_ticker_columns(returns)

    momentum_6m = compute_momentum(prices, window=126)
    momentum_12m = compute_momentum(prices, window=252)
    volatility = compute_volatility(returns)
    trend = compute_trend(prices, window=200)
    beta = compute_beta(returns, market_col="SPY", window=252)

    momentum_6m.to_parquet(base / "features" / "momentum_6m.parquet")
    momentum_12m.to_parquet(base / "features" / "momentum_12m.parquet")
    volatility.to_parquet(base / "features" / "volatility.parquet")
    trend.to_parquet(base / "features" / "trend.parquet")
    beta.to_parquet(base / "features" / "beta.parquet")