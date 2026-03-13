import pandas as pd

def forward_fill(df):

    return df.ffill()

def flatten_price_data(price_df):

    if isinstance(price_df.columns, pd.MultiIndex):

        price_df = price_df["Close"]

    return price_df