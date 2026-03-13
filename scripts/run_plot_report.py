import os
import pandas as pd
import matplotlib.pyplot as plt

OUTPUT_DIR = "images"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def run():
    bt = pd.read_parquet("data/processed/backtest_results.parquet").copy()
    bt.index = pd.to_datetime(bt.index)

    yearly = pd.read_parquet("data/processed/benchmark_yearly_returns.parquet").copy()

    # 1. 누적성과
    strategy_nav = (1 + bt["net_return"]).cumprod()
    benchmark_nav = (1 + bt["benchmark_return"]).cumprod()

    plt.figure(figsize=(12, 6))
    plt.plot(strategy_nav.index, strategy_nav, label="Strategy")
    plt.plot(benchmark_nav.index, benchmark_nav, label="SPY")
    plt.title("Cumulative Returns")
    plt.xlabel("Date")
    plt.ylabel("Cumulative NAV")
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/cumulative_returns.png", dpi=150)
    plt.close()

    # 2. Drawdown
    strategy_dd = strategy_nav / strategy_nav.cummax() - 1
    benchmark_dd = benchmark_nav / benchmark_nav.cummax() - 1

    plt.figure(figsize=(12, 6))
    plt.plot(strategy_dd.index, strategy_dd, label="Strategy")
    plt.plot(benchmark_dd.index, benchmark_dd, label="SPY")
    plt.title("Drawdown Comparison")
    plt.xlabel("Date")
    plt.ylabel("Drawdown")
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/drawdown_comparison.png", dpi=150)
    plt.close()

    # 3. 연도별 수익률 비교
    plt.figure(figsize=(12, 6))
    x = range(len(yearly.index))
    width = 0.35

    plt.bar([i - width / 2 for i in x], yearly["Strategy"], width=width, label="Strategy")
    plt.bar([i + width / 2 for i in x], yearly["SPY"], width=width, label="SPY")

    plt.xticks(list(x), yearly.index.astype(str), rotation=45)
    plt.title("Yearly Returns: Strategy vs SPY")
    plt.xlabel("Year")
    plt.ylabel("Return")
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/yearly_returns.png", dpi=150)
    plt.close()

    print("Saved plots to images/")


if __name__ == "__main__":
    run()