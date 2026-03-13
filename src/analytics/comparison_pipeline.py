import pandas as pd

from src.analytics.risk_metrics import calculate_drawdown_series
from src.analytics.performance_metrics import calculate_rolling_sharpe


def run_comparison_analysis() -> pd.DataFrame:

    df = pd.read_parquet("data/processed/backtest_results.parquet")

    # drawdown
    df["strategy_drawdown"] = calculate_drawdown_series(df["nav"])
    df["benchmark_drawdown"] = calculate_drawdown_series(df["benchmark_nav"])

    # rolling sharpe
    df["strategy_rolling_sharpe_12m"] = calculate_rolling_sharpe(df["net_return"], window=12)
    df["benchmark_rolling_sharpe_12m"] = calculate_rolling_sharpe(df["benchmark_return"], window=12)

    df.to_parquet("data/processed/backtest_comparison.parquet")

    return df