from src.backtest.backtest_sensitivity import run_transaction_cost_sensitivity
from src.analytics.cost_sensitivity_report import build_cost_sensitivity_report
import pandas as pd


def run():
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 2000)

    run_transaction_cost_sensitivity(cost_rates=[0.002, 0.004, 0.006])
    report = build_cost_sensitivity_report()

    print(report)


if __name__ == "__main__":
    run()