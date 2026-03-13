import numpy as np
import pandas as pd


def _annualized_return(returns: pd.Series, periods_per_year: int = 12) -> float:
    returns = returns.dropna()
     
    if len(returns) == 0:
        return np.nan
    
    total = (1 + returns).prod()
    years = len(returns) / periods_per_year

    if years == 0:
        return np.nan
    
    return total ** (1 / years) - 1


def _annualized_volatility(returns: pd.Series, periods_per_year: int = 12) -> float:
    returns = returns.dropna()

    if len(returns) == 0:
        return np.nan
    
    return returns.std() * np.sqrt(periods_per_year)


def _sharpe_ratio(returns: pd.Series, periods_per_year: int = 12) -> float:
    returns = returns.dropna()

    if len(returns) == 0 or returns.std() == 0:
        return np.nan
    
    return returns.mean() / returns.std() * np.sqrt(periods_per_year)


def _max_drawdown(nav: pd.Series) -> float:
    nav = nav.dropna()

    if len(nav) == 0:
        return np.nan
    
    running_max = nav.cummax()
    dd = nav / running_max - 1

    return dd.min()


def summarize_period(df: pd.DataFrame, start: str, end: str, label: str) -> dict:
    sub = df[(df.index >= pd.Timestamp(start)) & (df.index <= pd.Timestamp(end))].copy()

    strat_ret = sub["net_return"]
    spy_ret = sub["benchmark_return"]

    strat_nav = (1 + strat_ret).cumprod()
    spy_nav = (1 + spy_ret).cumprod()

    return {
        "label": label,
        "start": start,
        "end": end,
        "strategy_cagr": _annualized_return(strat_ret),
        "strategy_vol": _annualized_volatility(strat_ret),
        "strategy_sharpe": _sharpe_ratio(strat_ret),
        "strategy_mdd": _max_drawdown(strat_nav),
        "spy_cagr": _annualized_return(spy_ret),
        "spy_vol": _annualized_volatility(spy_ret),
        "spy_sharpe": _sharpe_ratio(spy_ret),
        "spy_mdd": _max_drawdown(spy_nav),
        "excess_cagr": _annualized_return(strat_ret) - _annualized_return(spy_ret),
    }


def run_regime_slice_report(
    backtest_path: str = "data/processed/backtest_results.parquet",
) -> pd.DataFrame:
    df = pd.read_parquet(backtest_path).copy()
    df.index = pd.to_datetime(df.index)

    periods = [
        ("2018-09-30", "2018-12-31", "Q4 2018 tech/growth selloff"),
        ("2021-11-30", "2022-12-31", "2022 tech drawdown"),
        ("2024-07-31", "2025-03-31", "recent weak regime"),
    ]

    rows = [summarize_period(df, start, end, label) for start, end, label in periods]
    result = pd.DataFrame(rows)
    result.to_parquet("data/processed/regime_slice_report.parquet")
    
    return result