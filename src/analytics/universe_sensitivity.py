import numpy as np
import pandas as pd

from config.universe import ETF_UNIVERSE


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


def summarize_backtest(df: pd.DataFrame) -> dict:
    strat_ret = df["net_return"]
    spy_ret = df["benchmark_return"]

    return {
        "strategy_cagr": _annualized_return(strat_ret),
        "strategy_vol": _annualized_volatility(strat_ret),
        "strategy_sharpe": _sharpe_ratio(strat_ret),
        "strategy_mdd": _max_drawdown(df["nav"]),
        "spy_cagr": _annualized_return(spy_ret),
        "excess_cagr": _annualized_return(strat_ret) - _annualized_return(spy_ret),
    }


def build_leave_one_out_universes():
    fallback = "SHY"
    offensive = [x for x in ETF_UNIVERSE if x != fallback]

    universes = []

    universes.append(("BASE", ETF_UNIVERSE.copy()))

    for asset in offensive:
        new_universe = [x for x in ETF_UNIVERSE if x != asset]
        universes.append((f"DROP_{asset}", new_universe))

    return universes