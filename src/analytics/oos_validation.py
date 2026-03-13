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


def _summary(returns: pd.Series) -> dict:
    nav = (1 + returns.dropna()).cumprod()
    
    return {
        "CAGR": _annualized_return(returns),
        "Volatility": _annualized_volatility(returns),
        "Sharpe": _sharpe_ratio(returns),
        "Max Drawdown": _max_drawdown(nav),
    }


def run_oos_validation(
    backtest_path: str = "data/processed/backtest_results.parquet",
    split_date: str = "2021-01-01",
) -> pd.DataFrame:
    df = pd.read_parquet(backtest_path).copy()
    df.index = pd.to_datetime(df.index)

    split_date = pd.Timestamp(split_date)

    train = df[df.index < split_date].copy()
    test = df[df.index >= split_date].copy()

    strategy_train = _summary(train["net_return"])
    strategy_test = _summary(test["net_return"])

    benchmark_train = _summary(train["benchmark_return"])
    benchmark_test = _summary(test["benchmark_return"])

    result = pd.DataFrame(
        {
            "Strategy_Train": strategy_train,
            "Strategy_Test": strategy_test,
            "SPY_Train": benchmark_train,
            "SPY_Test": benchmark_test,
        }
    )

    result.to_parquet("data/processed/oos_validation.parquet")
    
    return result