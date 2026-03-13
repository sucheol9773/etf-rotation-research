import pandas as pd


def momentum_score(momentum_df: pd.DataFrame) -> pd.DataFrame:
    score = momentum_df.rank(axis=1, pct=True)
    return score


def volatility_score(volatility_df):
    inv_vol = 1 / volatility_df
    score = inv_vol.rank(axis=1, pct=True)
    return score


def trend_score(trend_df):
    score = trend_df.rank(axis=1, pct=True)
    return score


def low_beta_score(beta_df):
    """
    beta가 낮을수록 높은 점수
    """
    inv_beta = -beta_df
    score = inv_beta.rank(axis=1, pct=True)
    return score


def defensive_score(volatility_df, beta_df):
    """
    low volatility + low beta 혼합 defensive factor
    """
    inv_vol = 1 / volatility_df
    vol_score = inv_vol.rank(axis=1, pct=True)

    inv_beta = -beta_df
    beta_score = inv_beta.rank(axis=1, pct=True)

    score = 0.5 * vol_score + 0.5 * beta_score
    return score