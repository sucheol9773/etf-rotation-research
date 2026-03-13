from src.analytics.comparison_pipeline import run_comparison_analysis


def run():
    df = run_comparison_analysis()
    print(df.tail())


if __name__ == "__main__":
    run()