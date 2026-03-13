import pandas as pd
import yfinance as yf
from pathlib import Path

from config.settings import DOWNLOAD_START_DATE, END_DATE, RAW_DATA_PATH
from config.data_config import FX_SERIES
from src.data.data_manager import save_parquet


def download_fx_data() -> pd.DataFrame:

    fx = yf.download(
        FX_SERIES,
        start=DOWNLOAD_START_DATE,
        end=END_DATE
    )

    save_path = Path(RAW_DATA_PATH) / "fx" / "fx_data.parquet"

    save_parquet(fx, save_path)

    return fx