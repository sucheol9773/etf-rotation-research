import yfinance as yf
import pandas as pd
from pathlib import Path

from config.settings import DOWNLOAD_START_DATE, END_DATE, RAW_DATA_PATH
from config.data_config import MARKET_INDICATORS
from src.data.data_manager import save_parquet


def download_market_indicators() -> pd.DataFrame:

    series_list = []

    for name, ticker in MARKET_INDICATORS.items():

        df = yf.download(
            ticker,
            start=DOWNLOAD_START_DATE,
            end=END_DATE,
            auto_adjust=True
        )

        # MultiIndex 제거
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        series = df["Close"]
        series.name = name

        series_list.append(series)

    market_df = pd.concat(series_list, axis=1)

    save_path = Path(RAW_DATA_PATH) / "market" / "macro_market_indicators.parquet"

    save_parquet(market_df, save_path)

    return market_df