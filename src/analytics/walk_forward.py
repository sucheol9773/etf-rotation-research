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


def _sharpe_ratio(returns: pd.Series, periods_per_year: int = 12, rf: float = 0.0) -> float:
    returns = returns.dropna()
    
    if len(returns) == 0 or returns.std() == 0:
        return np.nan

    excess = returns - rf / periods_per_year
    
    return excess.mean() / returns.std() * np.sqrt(periods_per_year)


def _max_drawdown(nav: pd.Series) -> float:
    nav = nav.dropna()
    
    if len(nav) == 0:
        return np.nan

    running_max = nav.cummax()
    dd = nav / running_max - 1
    
    return dd.min()


def _metrics(returns: pd.Series) -> dict:
    nav = (1 + returns.dropna()).cumprod()
    
    return {
        "CAGR": _annualized_return(returns),
        "Volatility": _annualized_volatility(returns),
        "Sharpe": _sharpe_ratio(returns),
        "Max Drawdown": _max_drawdown(nav),
    }


def run_walk_forward_validation(
    backtest_path: str = "data/processed/backtest_results.parquet",
    train_months: int = 60,
    test_months: int = 12,
) -> pd.DataFrame:
    df = pd.read_parquet(backtest_path).copy()
    df.index = pd.to_datetime(df.index)
    df = df.sort_index()

    dates = df.index.unique()
    results = []

    start_idx = train_months

    while start_idx + test_months <= len(dates):
        train_start = dates[start_idx - train_months]
        train_end = dates[start_idx - 1]
        test_start = dates[start_idx]
        test_end = dates[start_idx + test_months - 1]

        train_df = df[(df.index >= train_start) & (df.index <= train_end)]
        test_df = df[(df.index >= test_start) & (df.index <= test_end)]

        strat_test = _metrics(test_df["net_return"])
        spy_test = _metrics(test_df["benchmark_return"])

        results.append(
            {
                "train_start": train_start,
                "train_end": train_end,
                "test_start": test_start,
                "test_end": test_end,
                "strategy_test_cagr": strat_test["CAGR"],
                "strategy_test_sharpe": strat_test["Sharpe"],
                "strategy_test_mdd": strat_test["Max Drawdown"],
                "spy_test_cagr": spy_test["CAGR"],
                "spy_test_sharpe": spy_test["Sharpe"],
                "spy_test_mdd": spy_test["Max Drawdown"],
                "excess_cagr": strat_test["CAGR"] - spy_test["CAGR"],
            }
        )

        start_idx += test_months

    result_df = pd.DataFrame(results)
    result_df.to_parquet("data/processed/walk_forward_validation.parquet")

    return result_df