from src.data.downloader import download_etf_data
from src.data.fred_loader import download_macro_data
from src.data.fx_loader import download_fx_data
from src.data.market_loader import download_market_indicators


def run():

    print("Downloading ETF data...")
    download_etf_data()

    print("Downloading macro data...")
    download_macro_data()

    print("Downloading FX data...")
    download_fx_data()

    print("Downloading market indicators data...")
    download_market_indicators()

    print("All data saved.")


if __name__ == "__main__":
    run()