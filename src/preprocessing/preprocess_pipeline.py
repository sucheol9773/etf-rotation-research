from src.preprocessing.align_calendar import align_to_market_calendar
from src.preprocessing.clean_data import forward_fill
from src.preprocessing.macro_lag import apply_macro_lag
from src.preprocessing.returns import compute_returns
from src.data.processed_data_manager import save_processed
from src.utils.column_utils import flatten_ticker_columns


def run_preprocessing(price_df, macro_df, market_df):

    # 핵심: OHLCV -> Close만 사용
    price_df = flatten_ticker_columns(price_df)

    market_index = price_df.index

    # macro 처리
    macro_df = align_to_market_calendar(macro_df, market_index)
    macro_df = forward_fill(macro_df)
    macro_df = apply_macro_lag(macro_df)

    # market indicator 처리
    market_df = align_to_market_calendar(market_df, market_index)
    market_df = forward_fill(market_df)

    # return 계산
    returns = compute_returns(price_df)

    # 저장
    save_processed(price_df, "prices", "prices.parquet")
    save_processed(returns, "returns", "returns.parquet")
    save_processed(macro_df, "macro", "macro.parquet")
    save_processed(market_df, "macro", "market_indicators.parquet")

    return price_df, returns, macro_df, market_df