import pandas as pd

from src.backtest.portfolio_tracker import calculate_portfolio_returns
from src.execution.transaction_cost import calculate_transaction_costs
from src.analytics.benchmark import build_benchmark_returns, build_benchmark_nav


def run_backtest() -> pd.DataFrame:
    weights = pd.read_parquet("data/processed/executed_weights.parquet")
    returns = pd.read_parquet("data/processed/returns/returns.parquet")

    weights.index.name = "date"
    returns.index.name = "date"

    # 전략 수익률
    portfolio_returns = calculate_portfolio_returns(weights, returns)

    # 거래비용
    costs = calculate_transaction_costs(weights, cost_rate=0.002)
    costs.index.name = "date"
    costs = costs.reindex(portfolio_returns.index).fillna(0)

    net_returns = portfolio_returns - costs

    # 전략 NAV
    nav = (1 + net_returns).cumprod()

    # benchmark
    benchmark_returns = build_benchmark_returns(returns, benchmark_ticker="SPY")
    benchmark_returns = benchmark_returns.reindex(net_returns.index)

    benchmark_nav = build_benchmark_nav(benchmark_returns)

    result = pd.DataFrame({
        "portfolio_return": portfolio_returns,
        "transaction_cost": costs,
        "net_return": net_returns,
        "nav": nav,
        "benchmark_return": benchmark_returns,
        "benchmark_nav": benchmark_nav,
    })

    result.to_parquet("data/processed/backtest_results.parquet")

    return result