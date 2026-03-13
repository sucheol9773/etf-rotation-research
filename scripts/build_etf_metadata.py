from pathlib import Path

from config.settings import DATA_PATH
from src.data.alpha_vantage_listings import extract_delisting_metadata
from src.data.etf_metadata import (
    load_etf_tickers,
    fetch_yfinance_metadata_bulk,
    apply_manual_metadata,
    apply_listing_status_metadata,
    save_etf_metadata,
)


def run():
    tickers = load_etf_tickers()

    print(f"Loaded {len(tickers)} ETF tickers")
    print("Fetching metadata from yfinance...")
    metadata_df = fetch_yfinance_metadata_bulk(tickers)

    print("Applying manual metadata...")
    metadata_df = apply_manual_metadata(metadata_df)

    print("Fetching listing/delisting status from Alpha Vantage...")
    listing_df = extract_delisting_metadata(tickers)

    if listing_df.empty:
        print("[Warning] Alpha Vantage listing data unavailable. Proceeding without delisting metadata.")
    else:
        metadata_df = apply_listing_status_metadata(metadata_df, listing_df)

    save_path = Path(DATA_PATH) / "cache" / "etf_metadata.parquet"
    save_etf_metadata(metadata_df, save_path)

    print(f"ETF metadata saved to: {save_path}")
    print(metadata_df.head())


if __name__ == "__main__":
    run()