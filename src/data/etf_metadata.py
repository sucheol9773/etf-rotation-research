from pathlib import Path

import pandas as pd
import yfinance as yf

from config.settings import DATA_PATH
from config.etf_manual_metadata import ETF_MANUAL_METADATA
from config.etf_metadata_column import ETF_METADATA_COLUMNS

from config.universe import ETF_UNIVERSE


def load_etf_tickers() -> list[str]:

    return sorted(set(ETF_UNIVERSE))


def _safe_datetime_from_unix_seconds(value) -> pd.Timestamp:
    
    if value is None or pd.isna(value):
        return pd.NaT
    
    try:
        return pd.to_datetime(value, unit="s")
    
    except Exception:
        return pd.NaT


def _safe_datetime_from_unix_milliseconds(value) -> pd.Timestamp:
    if value is None or pd.isna(value):
        return pd.NaT
    
    try:
        return pd.to_datetime(value, unit="ms")
    
    except Exception:
        return pd.NaT


def fetch_yfinance_metadata(ticker: str) -> dict:
    info = {}

    try:
        etf = yf.Ticker(ticker)
        info = etf.info or {}

    except Exception as e:
        print(f"[yfinance] Failed to fetch {ticker}: {e}")

    inception = _safe_datetime_from_unix_seconds(info.get("fundInceptionDate"))

    if pd.isna(inception):
        inception = _safe_datetime_from_unix_milliseconds(
            info.get("firstTradeDateMilliseconds")
        )

    row = {
        "Ticker": ticker,
        "Inception": inception,
        "DelistingDate": pd.NaT,
        "ListingStatus": None,
        "ExpenseRatio": info.get("netExpenseRatio"),
        "IndexTracked": None,
        "AssetClass": info.get("category"),
        "Structure": info.get("legalType"),
        "AUM": info.get("totalAssets") or info.get("netAssets"),
        "AvgVolume1M": info.get("averageVolume"),
        "AvgVolume3M": info.get("averageDailyVolume3Month"),
        "Issuer": None,
        "FundFamily": info.get("fundFamily"),
        "Bid": info.get("bid"),
        "Ask": info.get("ask"),
        "Region": info.get("region"),
        "DividendYield": info.get("dividendYield") or info.get("yield"),
    }

    return row


def fetch_yfinance_metadata_bulk(tickers: list[str]) -> pd.DataFrame:
    rows = [fetch_yfinance_metadata(ticker) for ticker in tickers]
    df = pd.DataFrame(rows)
    return df.reindex(columns=ETF_METADATA_COLUMNS)


def apply_manual_metadata(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    manual_df = pd.DataFrame.from_dict(ETF_MANUAL_METADATA, orient="index")
    manual_df.index.name = "Ticker"
    manual_df = manual_df.reset_index()

    df = df.merge(manual_df, on="Ticker", how="left", suffixes=("", "_manual"))

    for col in ["IndexTracked", "Issuer"]:
        manual_col = f"{col}_manual"
        if manual_col in df.columns:
            df[col] = df[col].combine_first(df[manual_col])
            df = df.drop(columns=[manual_col])

    return df


def save_etf_metadata(df: pd.DataFrame, path: str | Path | None = None) -> Path:
    if path is None:
        path = Path(DATA_PATH) / "cache" / "etf_metadata.parquet"
    else:
        path = Path(path)

    path.parent.mkdir(parents=True, exist_ok=True)
    df = df.reindex(columns=ETF_METADATA_COLUMNS)
    df.to_parquet(path, index=False)
    
    return path

def apply_listing_status_metadata(df: pd.DataFrame, listing_df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["Ticker"] = df["Ticker"].astype(str).str.upper()
    listing_df = listing_df.copy()
    listing_df["Ticker"] = listing_df["Ticker"].astype(str).str.upper()

    df = df.merge(listing_df, on="Ticker", how="left", suffixes=("", "_av"))

    if "IPODate" in df.columns:
        df["Inception"] = df["Inception"].combine_first(df["IPODate"])
        df = df.drop(columns=["IPODate"])

    if "DelistingDate_av" in df.columns:
        df["DelistingDate"] = df["DelistingDate"].combine_first(df["DelistingDate_av"])
        df = df.drop(columns=["DelistingDate_av"])

    if "ListingStatus_av" in df.columns:
        df["ListingStatus"] = df["ListingStatus"].combine_first(df["ListingStatus_av"])
        df = df.drop(columns=["ListingStatus_av"])

    return df