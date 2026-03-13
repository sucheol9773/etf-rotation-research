import pandas as pd

# 예시 target_vol=0.10
def apply_volatility_targeting(weights_df, returns_df, target_vol=0.10, window=63):

    port_returns = (weights_df.shift(1) * returns_df).sum(axis=1)

    realized_vol = port_returns.rolling(window).std() * (252 ** 0.5)

    leverage = target_vol / realized_vol

    leverage = leverage.clip(upper=2)

    scaled_weights = weights_df.mul(leverage, axis=0)

    return scaled_weights