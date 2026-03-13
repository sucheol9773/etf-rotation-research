import pandas as pd


def flatten_ticker_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    MultiIndex 컬럼에서 Close만 선택해서 ticker 단일 컬럼으로 변환
    예:
        ('Close', 'SPY') -> 'SPY'
    """
    df = df.copy()

    if isinstance(df.columns, pd.MultiIndex):
        first_level = df.columns.get_level_values(0)

        if "Close" in first_level:
            df = df["Close"]
        else:
            raise ValueError("MultiIndex columns found but 'Close' level is missing.")

    return df