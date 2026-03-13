from io import StringIO
import requests
import pandas as pd

from config.data_config import ALPHA_VANTAGE_API_KEY


LISTING_STATUS_URL = "https://www.alphavantage.co/query"


def fetch_listing_status(state: str = "active") -> pd.DataFrame:
    params = {
        "function": "LISTING_STATUS",
        "state": state,
        "apikey": ALPHA_VANTAGE_API_KEY,
    }

    response = requests.get(LISTING_STATUS_URL, params=params, timeout=30)
    response.raise_for_status()

    text = response.text.strip()

    if not text:
        return pd.DataFrame()

    bad_prefixes = [
        "{",
        "Thank you for using Alpha Vantage",
        "Our standard API rate limit",
        "Error",
        "Note",
        "Information",
    ]

    if any(text.startswith(prefix) for prefix in bad_prefixes):
        print(f"[AlphaVantage] Non-tabular response for state={state}: {text[:200]}")

        return pd.DataFrame()

    try:
        df = pd.read_csv(StringIO(text))

    except Exception as e:
        print(f"[AlphaVantage] Failed to parse CSV for state={state}: {e}")

        return pd.DataFrame()

    return df


def fetch_all_listing_status() -> pd.DataFrame:

    active_df = fetch_listing_status("active")
    delisted_df = fetch_listing_status("delisted")

    frames = [df for df in [active_df, delisted_df] if not df.empty]

    if not frames:
        return pd.DataFrame()

    df = pd.concat(frames, axis=0, ignore_index=True)

    rename_map = {
        "symbol": "Ticker",
        "name": "Name",
        "exchange": "Exchange",
        "assetType": "AssetType",
        "ipoDate": "IPODate",
        "delistingDate": "DelistingDate",
        "status": "ListingStatus",
    }
    df = df.rename(columns=rename_map)

    if "Ticker" not in df.columns:
        print(f"[AlphaVantage] Unexpected columns: {list(df.columns)}")
    
        return pd.DataFrame()

    df["Ticker"] = df["Ticker"].astype(str).str.upper()

    for col in ["IPODate", "DelistingDate"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    df = df.drop_duplicates(subset=["Ticker"], keep="first")

    return df


def extract_delisting_metadata(tickers: list[str]) -> pd.DataFrame:
    listings = fetch_all_listing_status()

    if listings.empty or "Ticker" not in listings.columns:
        return pd.DataFrame(
            columns=["Ticker", "IPODate", "DelistingDate", "AssetType", "ListingStatus"]
        )

    tickers = [t.upper() for t in tickers]

    keep_cols = ["Ticker", "IPODate", "DelistingDate", "AssetType", "ListingStatus"]
    keep_cols = [c for c in keep_cols if c in listings.columns]

    result = listings[listings["Ticker"].isin(tickers)][keep_cols].copy()
    
    return result