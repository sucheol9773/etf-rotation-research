from src.analytics.benchmark_report_pipeline import run_benchmark_report


def run():
    summary, extra, yearly = run_benchmark_report()

    print("\n=== Summary ===")
    print(summary)

    print("\n=== Extra Metrics ===")
    print(extra)

    print("\n=== Yearly Returns ===")
    print(yearly)


if __name__ == "__main__":
    run()