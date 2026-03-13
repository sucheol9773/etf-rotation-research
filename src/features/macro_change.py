def compute_macro_change(macro_df, window=12):

    macro_change = macro_df.pct_change(window)

    return macro_change