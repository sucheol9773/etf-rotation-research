import numpy as np
import pandas as pd


def calculate_sortino_ratio(returns: pd.Series) -> float:
    downside = returns[returns < 0]

    downside_std = downside.std()

    return returns.mean() / downside_std * np.sqrt(12)


def calculate_calmar_ratio(cagr: float, max_dd: float) -> float:
    return cagr / abs(max_dd)


def calculate_drawdown_series(nav: pd.Series) -> pd.Series:
    running_max = nav.cummax()
    drawdown = nav / running_max - 1
    
    return drawdown