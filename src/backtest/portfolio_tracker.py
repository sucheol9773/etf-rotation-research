import pandas as pd


def calculate_portfolio_returns(
    weights: pd.DataFrame,
    returns: pd.DataFrame
) -> pd.Series:

    # daily weights 확장
    daily_weights = weights.reindex(returns.index)

    daily_weights = daily_weights.ffill()

    # execution delay
    daily_weights = daily_weights.shift(1)

    # NaN 제거
    daily_weights = daily_weights.dropna()

    # weight normalization (매우 중요)
    daily_weights = daily_weights.div(daily_weights.sum(axis=1), axis=0)

    # index alignment
    common_index = daily_weights.index.intersection(returns.index)

    daily_weights = daily_weights.loc[common_index]
    returns = returns.loc[common_index]

    # daily portfolio return
    portfolio_returns = (daily_weights * returns).sum(axis=1)

    # monthly aggregation
    portfolio_returns = (1 + portfolio_returns).resample("ME").prod() - 1

    return portfolio_returns