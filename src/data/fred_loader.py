import time
import pandas as pd
from fredapi import Fred

from config.data_config import FRED_API_KEY
from config.macro_series import MACRO_SERIES


def _fetch_series_with_retry(fred: Fred, series: str, max_retries: int = 3, sleep_seconds: int = 2) -> None:
    for attempt in range(1, max_retries + 1):
        try:
            data = fred.get_series(series)

            return data
        
        except Exception as e:
            print(f"[FRED] {series} fetch failed (attempt {attempt}/{max_retries}): {e}")

            if attempt < max_retries:
                time.sleep(sleep_seconds)

    print(f"[FRED] {series} skipped after {max_retries} failed attempts.")
    
    return None


def download_macro_data() -> pd.DataFrame:
    fred = Fred(api_key=FRED_API_KEY)

    macro_data = {}

    for name, series in MACRO_SERIES.items():
        data = _fetch_series_with_retry(fred, series, max_retries=3, sleep_seconds=2)

        if data is None:
            continue

        macro_data[name] = data

    if len(macro_data) == 0:
        raise ValueError("No macro series could be downloaded from FRED.")

    macro_df = pd.DataFrame(macro_data)
    macro_df.to_parquet("data/raw/macro/macro_data.parquet")

    return macro_df