def align_to_market_calendar(df, market_index):

    df = df.reindex(market_index)

    return df