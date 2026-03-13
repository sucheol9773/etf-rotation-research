from src.analytics.style_weakness_report import run_style_weakness_report
import pandas as pd


def run():
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 2000)

    report, flags = run_style_weakness_report()

    print("=== Style Weakness Report ===")
    print(report)

    print("\n=== Months flagged as growth-tech weak (tail) ===")
    print(flags.tail(12))


if __name__ == "__main__":
    run()