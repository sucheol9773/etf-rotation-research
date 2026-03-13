import pandas as pd
from pathlib import Path
from config.settings import PROCESSED_DATA_PATH


def save_processed(df: pd.DataFrame, subfolder: str, filename: str) -> pd.DataFrame:

    path = Path(PROCESSED_DATA_PATH) / subfolder / filename

    path.parent.mkdir(parents=True, exist_ok=True)

    df.to_parquet(path)