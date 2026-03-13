import pandas as pd


def compute_beta(returns_df: pd.DataFrame, market_col: str = "SPY", window: int = 252) -> pd.DataFrame:
    """
    rolling beta 계산
    beta(asset) = cov(asset, market) / var(market)
    """

    if market_col not in returns_df.columns:
        raise ValueError(f"{market_col} not found in returns columns.")

    market_ret = returns_df[market_col]
    market_var = market_ret.rolling(window).var()

    beta_df = pd.DataFrame(index=returns_df.index, columns=returns_df.columns, dtype=float)

    for col in returns_df.columns:
        cov = returns_df[col].rolling(window).cov(market_ret)
        beta_df[col] = cov / market_var

    return beta_df