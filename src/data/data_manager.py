import pandas as pd
from pathlib import Path


def save_parquet(df: pd.DataFrame, path: str) -> None:

    path = Path(path)

    # 폴더 없으면 생성
    path.parent.mkdir(parents=True, exist_ok=True)

    df.to_parquet(path)


def load_parquet(path: str) -> pd.DataFrame:

    return pd.read_parquet(path)