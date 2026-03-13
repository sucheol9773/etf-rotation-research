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


def build_cost_sensitivity_report(
    path: str = "data/processed/transaction_cost_sensitivity.parquet",
) -> pd.DataFrame:
    df = pd.read_parquet(path).copy()
    df.index = pd.to_datetime(df.index)

    rows = []

    for cost_rate, sub in df.groupby("cost_rate"):
        rows.append({
            "cost_rate": cost_rate,
            "strategy_cagr": _annualized_return(sub["net_return"]),
            "strategy_vol": _annualized_volatility(sub["net_return"]),
            "strategy_sharpe": _sharpe_ratio(sub["net_return"]),
            "strategy_mdd": _max_drawdown(sub["nav"]),
            "spy_cagr": _annualized_return(sub["benchmark_return"]),
            "excess_cagr": _annualized_return(sub["net_return"]) - _annualized_return(sub["benchmark_return"]),
            "avg_monthly_cost": sub["transaction_cost"].mean(),
        })

    report = pd.DataFrame(rows).sort_values("cost_rate").reset_index(drop=True)
    report.to_parquet("data/processed/transaction_cost_sensitivity_report.parquet")
    
    return report