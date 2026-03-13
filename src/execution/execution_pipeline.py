import pandas as pd

from src.execution.rebalance_engine import generate_rebalanced_weights
from src.execution.turnover_control import apply_turnover_control
from src.execution.transaction_cost import calculate_transaction_costs


def run_execution() -> list[pd.DataFrame, pd.DataFrame]:

    weights = pd.read_parquet("data/processed/final_portfolio_weights.parquet")

    # rebalance
    weights_rebalanced = generate_rebalanced_weights(weights)

    # turnover control
    weights_controlled = apply_turnover_control(weights_rebalanced)

    # transaction cost
    costs = calculate_transaction_costs(weights_controlled)

    # 저장
    weights_controlled.to_parquet("data/processed/executed_weights.parquet")

    costs_df = costs.to_frame(name="transaction_cost")
    costs_df.to_parquet("data/processed/transaction_costs.parquet")

    return weights_controlled, costs_df