import pandas as pd


def zscore(series: pd.Series, window: int = 36) -> pd.Series:
    mean = series.rolling(window).mean()
    std = series.rolling(window).std()

    z = (series - mean) / std
    return z


def build_macro_regime_score(macro_df: pd.DataFrame, market_df: pd.DataFrame) -> pd.Series:
    """
    1차 단순 macro regime score
    값이 높을수록 risk-on 성향
    """

    growth = pd.Series(0, index=macro_df.index, dtype=float)
    inflation = pd.Series(0, index=macro_df.index, dtype=float)
    credit = pd.Series(0, index=market_df.index, dtype=float)
    equity = pd.Series(0, index=market_df.index, dtype=float)

    # macro columns 예시 이름은 실제 저장 컬럼에 맞게 조정 필요
    if "INDPRO" in macro_df.columns:
        growth = macro_df["INDPRO"].pct_change(12)
    elif "PMI" in macro_df.columns:
        growth = macro_df["PMI"].diff(3)

    if "CPIAUCSL" in macro_df.columns:
        inflation = macro_df["CPIAUCSL"].pct_change(12)

    if "CREDIT_SPREAD" in market_df.columns:
        credit = -zscore(market_df["CREDIT_SPREAD"], window=36)

    if "SPY" in market_df.columns:
        equity = zscore(market_df["SPY"].pct_change(12), window=36)

    growth_z = zscore(growth, window=36)
    inflation_z = -zscore(inflation, window=36)

    score = (
        0.35 * growth_z
        + 0.20 * inflation_z
        + 0.20 * credit
        + 0.25 * equity
    )

    score.name = "macro_regime_score"

    return score