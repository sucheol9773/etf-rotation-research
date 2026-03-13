import pandas as pd

from src.analytics.performance_metrics import (
    calculate_cagr,
    calculate_volatility,
    calculate_sharpe_ratio,
    calculate_max_drawdown,
)

from src.analytics.risk_metrics import (
    calculate_sortino_ratio,
    calculate_calmar_ratio,
)


def run_analytics() -> pd.DataFrame:

    df = pd.read_parquet("data/processed/backtest_results.parquet")

    returns = df["net_return"]

    nav = df["nav"]

    cagr = calculate_cagr(nav)

    vol = calculate_volatility(returns)

    sharpe = calculate_sharpe_ratio(returns)

    max_dd = calculate_max_drawdown(nav)

    sortino = calculate_sortino_ratio(returns)

    calmar = calculate_calmar_ratio(cagr, max_dd)

    results = {
        "CAGR": cagr,
        "Volatility": vol,
        "Sharpe": sharpe,
        "Max Drawdown": max_dd,
        "Sortino": sortino,
        "Calmar": calmar
    }

    result_df = pd.DataFrame([results])

    result_df.to_parquet("data/processed/performance_metrics.parquet")

    return result_df