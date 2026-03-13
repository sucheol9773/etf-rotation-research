def compute_volatility(returns_df, window=63):

    volatility = returns_df.rolling(window).std()

    return volatility