import pandas as pd

from src.analytics.benchmark_report import (
    build_summary_report,
    build_yearly_return_table,
)


def run_benchmark_report() -> tuple:
    df = pd.read_parquet("data/processed/backtest_results.parquet")

    summary, extra = build_summary_report(df)
    yearly = build_yearly_return_table(df)

    summary.to_parquet("data/processed/benchmark_summary.parquet")
    extra.to_parquet("data/processed/benchmark_extra.parquet")
    yearly.to_parquet("data/processed/benchmark_yearly_returns.parquet")

    return summary, extra, yearly