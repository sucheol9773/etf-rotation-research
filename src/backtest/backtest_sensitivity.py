import pandas as pd

from src.backtest.portfolio_tracker import calculate_portfolio_returns
from src.execution.transaction_cost import calculate_transaction_costs
from src.analytics.benchmark import build_benchmark_returns


def run_transaction_cost_sensitivity(cost_rates: list = None) -> pd.DataFrame:
    if cost_rates is None:
        cost_rates = [0.002, 0.004, 0.006]

    weights = pd.read_parquet("data/processed/executed_weights.parquet")
    returns = pd.read_parquet("data/processed/returns/returns.parquet")

    weights.index.name = "date"
    returns.index.name = "date"

    portfolio_returns = calculate_portfolio_returns(weights, returns)
    benchmark_returns = build_benchmark_returns(returns, benchmark_ticker="SPY")
    benchmark_returns = benchmark_returns.reindex(portfolio_returns.index)

    all_results = []

    for cost_rate in cost_rates:
        costs = calculate_transaction_costs(weights, cost_rate=cost_rate)
        costs.index.name = "date"
        costs = costs.reindex(portfolio_returns.index).fillna(0)

        net_returns = portfolio_returns - costs
        nav = (1 + net_returns).cumprod()

        df = pd.DataFrame({
            "portfolio_return": portfolio_returns,
            "transaction_cost": costs,
            "net_return": net_returns,
            "nav": nav,
            "benchmark_return": benchmark_returns,
            "cost_rate": cost_rate,
        })

        all_results.append(df)

    result = pd.concat(all_results, axis=0)
    result.to_parquet("data/processed/transaction_cost_sensitivity.parquet")

    return result