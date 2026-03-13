import pandas as pd


def apply_trend_overlay(weights_df, prices_df, reduction=0.2):
    """
    reduction=0.2 means:
    risk-off 시 기존 weight의 20%만 줄이고 80%는 유지
    """

    if isinstance(prices_df.columns, pd.MultiIndex):
        prices_df = prices_df["Close"]

    if "SPY" not in prices_df.columns:
        raise ValueError("SPY not found in price data")

    spy = prices_df["SPY"]
    ma200 = spy.rolling(200).mean()

    risk_off = spy < ma200
    risk_off = risk_off.reindex(weights_df.index).fillna(False)

    adjusted_weights = weights_df.copy()

    # 기존 0.5 대신 0.8 유지
    adjusted_weights.loc[risk_off] = adjusted_weights.loc[risk_off] * (1 - reduction)

    return adjusted_weights