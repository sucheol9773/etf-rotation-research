import pandas as pd
import numpy as np


def calculate_cagr(nav: pd.Series) -> float:
    if len(nav) < 2:
        return float("nan")

    total_return = nav.iloc[-1] / nav.iloc[0]
    years = (nav.index[-1] - nav.index[0]).days / 365

    cagr = total_return ** (1 / years) - 1

    return cagr


def calculate_volatility(returns: pd.Series) -> float:
    return returns.std() * np.sqrt(12)


def calculate_sharpe_ratio(returns: pd.Series, risk_free: float =0) -> float:
    excess_returns = returns - risk_free / 12

    return excess_returns.mean() / returns.std() * np.sqrt(12)


def calculate_max_drawdown(nav: pd.Series) -> float:
    running_max = nav.cummax()
    drawdown = nav / running_max - 1
    
    return drawdown.min()


def calculate_rolling_sharpe(returns: pd.Series, window: int = 12, risk_free: float = 0) -> pd.Series:
    excess = returns - risk_free / 12
    rolling_mean = excess.rolling(window).mean()
    rolling_std = returns.rolling(window).std()

    rolling_sharpe = (rolling_mean / rolling_std) * np.sqrt(12)
    rolling_sharpe.name = f"rolling_sharpe_{window}m"

    return rolling_sharpe