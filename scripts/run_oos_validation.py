from src.analytics.oos_validation import run_oos_validation


def run():
    result = run_oos_validation(
        backtest_path="data/processed/backtest_results.parquet",
        split_date="2021-01-01",
    )
    print(result)


if __name__ == "__main__":
    run()