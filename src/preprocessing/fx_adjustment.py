def apply_fx_adjustment(price_df, fx_series):

    adjusted = price_df.multiply(fx_series, axis=0)

    return adjusted