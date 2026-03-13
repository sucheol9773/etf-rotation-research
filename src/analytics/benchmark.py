import pandas as pd


def build_benchmark_returns(returns_df: pd.DataFrame, benchmark_ticker: str = "SPY") -> pd.Series:
    if benchmark_ticker not in returns_df.columns:
        raise ValueError(f"{benchmark_ticker} not found in returns columns.")

    benchmark_daily = returns_df[benchmark_ticker].copy()

    benchmark_monthly = (1 + benchmark_daily).resample("ME").prod() - 1
    benchmark_monthly.name = "benchmark_return"

    return benchmark_monthly


def build_benchmark_nav(benchmark_returns: pd.Series) -> pd.Series:
    benchmark_nav = (1 + benchmark_returns).cumprod()
    benchmark_nav.name = "benchmark_nav"
    
    return benchmark_nav