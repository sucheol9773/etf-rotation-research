import pandas as pd


def generate_rebalanced_weights(weights_df: pd.DataFrame) -> pd.DataFrame:

    # 월말 마지막 거래일 weight 사용
    monthly_weights = weights_df.resample("ME").last()

    return monthly_weights