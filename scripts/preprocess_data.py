import pandas as pd
from pathlib import Path

from config.settings import RAW_DATA_PATH
from src.preprocessing.preprocess_pipeline import run_preprocessing


def run():

    price = pd.read_parquet(
        Path(RAW_DATA_PATH) / "market" / "etf_prices.parquet"
    )

    macro = pd.read_parquet(
        Path(RAW_DATA_PATH) / "macro" / "macro_data.parquet"
    )

    market = pd.read_parquet(
        Path(RAW_DATA_PATH) / "market" / "macro_market_indicators.parquet"
    )

    run_preprocessing(price, macro, market)

    print('All data saved.')


if __name__ == "__main__":
    run()