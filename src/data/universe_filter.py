import pandas as pd

def filter_etf_universe(etf_meta: pd.DataFrame, backtest_start: pd.Timestamp):
    """
    etf_meta columns:
    ['Ticker', 'Inception', 'AssetClass', 'Index', 'ExpenseRatio']
    """

    etf_filtered = etf_meta[etf_meta['Inception'] <= backtest_start]

    etf_filtered = (
        etf_filtered.sort_values('ExpenseRatio')
        .groupby(['AssetClass', 'Ticker'])
        .first()
        .reset_index()
    )

    return etf_filtered


MIN_AUM = 1_000_000_000
MIN_AVG_VOLUME_3M = 500_000

def filter_universe_for_date(metadata_df: pd.DataFrame, date: pd.Timestamp) -> pd.DataFrame:
    df = metadata_df.copy()

    date = pd.Timestamp(date)

    # 날짜 조건
    df = df[df["Inception"].notna()]
    df = df[df["Inception"] <= date]

    # 상장폐지 조건
    if "DelistingDate" in df.columns:
        df = df[(df["DelistingDate"].isna()) | (date < df["DelistingDate"])]

    # 구조 조건
    if "Structure" in df.columns:
        df = df[df["Structure"] == "Exchange Traded Fund"]

    if "AssetType" in df.columns:
        df = df[df["AssetType"] == "ETF"]

    # 유동성 조건
    if "AUM" in df.columns:
        df = df[df["AUM"].fillna(0) >= MIN_AUM]

    if "AvgVolume3M" in df.columns:
        df = df[df["AvgVolume3M"].fillna(0) >= MIN_AVG_VOLUME_3M]

    # 동일 지수 중 가장 저렴한 ETF 선택
    if "IndexTracked" in df.columns:
        df = df.sort_values("ExpenseRatio", ascending=True)
        df = df.drop_duplicates(subset=["IndexTracked"], keep="first")

    return df.reset_index(drop=True)


def get_eligible_tickers(metadata_df: pd.DataFrame, date: pd.Timestamp) -> list[str]:
    filtered = filter_universe_for_date(metadata_df, date)

    return filtered["Ticker"].tolist()