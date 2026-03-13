from src.analytics.regime_slice_report import run_regime_slice_report
import pandas as pd


def run():
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 2000)

    result = run_regime_slice_report()
    print(result)


if __name__ == "__main__":
    run()