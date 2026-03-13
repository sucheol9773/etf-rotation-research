from src.analytics.walk_forward import run_walk_forward_validation
import pandas as pd


def run():
    result = run_walk_forward_validation(
        backtest_path="data/processed/backtest_results.parquet",
        train_months=60,
        test_months=12,
    )
    pd.set_option("display.max_columns", None)
    pd.set_option("display.max_rows", None)
    pd.set_option("display.width", 2000)
    print(result)


if __name__ == "__main__":
    run()