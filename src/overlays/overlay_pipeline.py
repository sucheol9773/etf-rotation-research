import pandas as pd


def run_overlays():

    weights = pd.read_parquet("data/processed/portfolio_weights.parquet")

    final_weights = weights.copy()
    final_weights.to_parquet("data/processed/final_portfolio_weights.parquet")

    return final_weights