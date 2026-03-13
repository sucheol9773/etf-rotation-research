import pandas as pd
import yfinance as yf
from config.universe import ETF_UNIVERSE
from config.settings import DOWNLOAD_START_DATE



def download_etf_data() -> pd.DataFrame:
    tickers = ETF_UNIVERSE
    df = yf.download(tickers, start=DOWNLOAD_START_DATE, auto_adjust=False)

    df.to_parquet("data/raw/market/etf_prices.parquet")

    return df