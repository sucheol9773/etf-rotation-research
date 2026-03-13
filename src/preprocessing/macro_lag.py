from config.data_config import MACRO_LAG


def apply_macro_lag(macro_df):

    lagged_df = macro_df.copy()

    for column in macro_df.columns:

        lag = MACRO_LAG.get(column, 30)

        lagged_df[column] = macro_df[column].shift(lag)

    return lagged_df