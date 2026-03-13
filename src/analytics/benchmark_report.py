import numpy as np
import pandas as pd


def annualized_return(returns: pd.Series, periods_per_year: int = 12) -> float:
    returns = returns.dropna()

    if len(returns) == 0:
        return np.nan

    total = (1 + returns).prod()
    years = len(returns) / periods_per_year
    if years == 0:
        return np.nan

    return total ** (1 / years) - 1


def annualized_volatility(returns: pd.Series, periods_per_year: int = 12) -> float:
    returns = returns.dropna()

    if len(returns) == 0:
        return np.nan
    
    return returns.std() * np.sqrt(periods_per_year)


def sharpe_ratio(returns: pd.Series, periods_per_year: int = 12, rf: float = 0.0) -> float:
    returns = returns.dropna()

    if len(returns) == 0 or returns.std() == 0:
        return np.nan

    excess = returns - rf / periods_per_year

    return excess.mean() / returns.std() * np.sqrt(periods_per_year)


def max_drawdown(nav: pd.Series) -> float:
    nav = nav.dropna()

    if len(nav) == 0:
        return np.nan

    running_max = nav.cummax()
    dd = nav / running_max - 1

    return dd.min()


def upside_capture(strategy_returns: pd.Series, benchmark_returns: pd.Series) -> float:
    df = pd.concat([strategy_returns, benchmark_returns], axis=1).dropna()
    df.columns = ["strategy", "benchmark"]

    up = df[df["benchmark"] > 0]

    if len(up) == 0:
        return np.nan

    strat_up = (1 + up["strategy"]).prod() - 1
    bench_up = (1 + up["benchmark"]).prod() - 1

    if bench_up == 0:
        return np.nan

    return strat_up / bench_up


def downside_capture(strategy_returns: pd.Series, benchmark_returns: pd.Series) -> float:
    df = pd.concat([strategy_returns, benchmark_returns], axis=1).dropna()
    df.columns = ["strategy", "benchmark"]

    down = df[df["benchmark"] < 0]
    
    if len(down) == 0:
        return np.nan

    strat_down = (1 + down["strategy"]).prod() - 1
    bench_down = (1 + down["benchmark"]).prod() - 1

    if bench_down == 0:
        return np.nan

    return strat_down / bench_down


def monthly_win_rate(strategy_returns: pd.Series, benchmark_returns: pd.Series) -> float:
    df = pd.concat([strategy_returns, benchmark_returns], axis=1).dropna()
    df.columns = ["strategy", "benchmark"]

    if len(df) == 0:
        return np.nan

    wins = (df["strategy"] > df["benchmark"]).sum()

    return wins / len(df)


def build_summary_report(df: pd.DataFrame) -> pd.DataFrame:
    strategy_returns = df["net_return"]
    benchmark_returns = df["benchmark_return"]

    report = pd.DataFrame(
        {
            "Strategy": [
                annualized_return(strategy_returns),
                annualized_volatility(strategy_returns),
                sharpe_ratio(strategy_returns),
                max_drawdown(df["nav"]),
            ],
            "SPY": [
                annualized_return(benchmark_returns),
                annualized_volatility(benchmark_returns),
                sharpe_ratio(benchmark_returns),
                max_drawdown(df["benchmark_nav"]),
            ],
        },
        index=["CAGR", "Volatility", "Sharpe", "Max Drawdown"],
    )

    extra = pd.DataFrame(
        {
            "Metric": [
                "Upside Capture",
                "Downside Capture",
                "Monthly Win Rate vs SPY",
            ],
            "Value": [
                upside_capture(strategy_returns, benchmark_returns),
                downside_capture(strategy_returns, benchmark_returns),
                monthly_win_rate(strategy_returns, benchmark_returns),
            ],
        }
    )

    return report, extra


def build_yearly_return_table(df: pd.DataFrame) -> pd.DataFrame:
    yearly = pd.DataFrame(
        {
            "Strategy": (1 + df["net_return"]).groupby(df.index.year).prod() - 1,
            "SPY": (1 + df["benchmark_return"]).groupby(df.index.year).prod() - 1,
        }
    )

    yearly["Excess"] = yearly["Strategy"] - yearly["SPY"]
    yearly.index.name = "Year"

    return yearly