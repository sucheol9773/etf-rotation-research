import pandas as pd
import numpy as np

from config.universe import ETF_UNIVERSE
from config.settings import BACKTEST_START_DATE


FALLBACK_ASSET = "SHY"
OFFENSIVE_ASSETS = [x for x in ETF_UNIVERSE if x != FALLBACK_ASSET]
RISK_SIGNAL_ASSETS = ["SMH", "QQQ", "IWF"]
BENCHMARK_ASSET = "SPY"


def _normalize_top_scores(scores: pd.Series, power: float = 1.5) -> pd.Series:
    scores = scores.copy()
    scores = scores.replace([np.inf, -np.inf], np.nan).dropna()

    if len(scores) == 0:
        return pd.Series(dtype=float)

    scores = scores[scores > 0]
    if len(scores) == 0:
        return pd.Series(dtype=float)

    max_val = scores.max()
    if max_val <= 0:
        return pd.Series(dtype=float)

    scaled = (scores / max_val) ** power

    if scaled.sum() == 0:
        return pd.Series(dtype=float)

    return scaled / scaled.sum()


def _get_live_assets_on_date(
    date: pd.Timestamp,
    metadata: pd.DataFrame,
    candidate_assets: list[str],
) -> list[str]:
    """
    해당 날짜에 실제로 존재하는(상장 후, 상장폐지 전) 자산만 반환.
    DelistingDate가 NaT면 계속 살아있는 것으로 간주.
    """
    live_assets = []

    for asset in candidate_assets:
        if asset not in metadata.index:
            continue

        inception = metadata.at[asset, "Inception"] if "Inception" in metadata.columns else pd.NaT
        delisting = metadata.at[asset, "DelistingDate"] if "DelistingDate" in metadata.columns else pd.NaT

        if pd.isna(inception):
            continue

        if date < pd.Timestamp(inception):
            continue

        if pd.notna(delisting) and date > pd.Timestamp(delisting):
            continue

        live_assets.append(asset)

    return live_assets


def allocate_portfolio():
    factor = pd.read_parquet("data/factors/composite_factor.parquet")
    momentum_12m = pd.read_parquet("data/processed/features/momentum_12m.parquet")
    returns = pd.read_parquet("data/processed/returns/returns.parquet")
    metadata = pd.read_parquet("data/cache/etf_metadata.parquet")

    # metadata index를 ticker로 맞춤
    if "Ticker" in metadata.columns:
        metadata = metadata.set_index("Ticker")

    factor.index = pd.to_datetime(factor.index)
    momentum_12m.index = pd.to_datetime(momentum_12m.index)
    returns.index = pd.to_datetime(returns.index)

    start_date = pd.Timestamp(BACKTEST_START_DATE)

    # 월간 수익률
    monthly_returns = (1 + returns).resample("ME").prod() - 1

    portfolio_weights = {}

    for date in factor.index:
        if date < start_date:
            continue

        if date not in momentum_12m.index:
            continue
        if date not in monthly_returns.index:
            continue

        factor_row = factor.loc[date].copy()
        mom12_row = momentum_12m.loc[date].copy()
        month_ret_row = monthly_returns.loc[date].copy()

        # 1) 이 날짜에 실제로 살아있는 offensive assets만 사용
        live_offensive_assets = _get_live_assets_on_date(
            date=date,
            metadata=metadata,
            candidate_assets=OFFENSIVE_ASSETS,
        )

        if len(live_offensive_assets) == 0:
            continue

        # 2) 컬럼에 실제 존재하는 것만 유지
        live_offensive_assets = [
            a for a in live_offensive_assets
            if a in factor_row.index and a in mom12_row.index
        ]

        if len(live_offensive_assets) == 0:
            continue

        factor_row = factor_row.loc[live_offensive_assets]
        mom12_row = mom12_row.loc[live_offensive_assets]

        # 3) 12M momentum 값이 존재하고 양수인 자산만 후보
        eligible = []
        for asset in live_offensive_assets:
            mom_val = mom12_row[asset]
            if pd.notna(mom_val) and mom_val > 0:
                eligible.append(asset)

        weights = pd.Series(0.0, index=live_offensive_assets + [FALLBACK_ASSET])

        # 후보가 없으면 SHY 100%
        if len(eligible) == 0:
            weights[FALLBACK_ASSET] = 1.0
            portfolio_weights[date] = weights
            continue

        ranked = factor_row.loc[eligible].sort_values(ascending=False)

        top_n = min(2, len(ranked))
        selected = ranked.iloc[:top_n]

        score_weights = _normalize_top_scores(selected, power=1.5)

        if len(score_weights) == 0:
            weights[FALLBACK_ASSET] = 1.0
            portfolio_weights[date] = weights
            continue

        for asset, w in score_weights.items():
            weights[asset] = w

        # -------------------------
        # 성장/기술 leadership 붕괴 신호
        # -------------------------
        signal_assets_available = all(
            asset in month_ret_row.index and pd.notna(month_ret_row[asset])
            for asset in RISK_SIGNAL_ASSETS + [BENCHMARK_ASSET]
        )

        growth_tech_weak = False
        if signal_assets_available:
            growth_tech_weak = all(
                month_ret_row[asset] < month_ret_row[BENCHMARK_ASSET]
                for asset in RISK_SIGNAL_ASSETS
            )

        # weak regime면 SHY 50%, offensive 50%
        if growth_tech_weak:
            for asset in score_weights.index:
                weights[asset] *= 0.5
            weights[FALLBACK_ASSET] = 0.5

        # 최종 정규화
        if weights.sum() > 0:
            weights = weights / weights.sum()

        portfolio_weights[date] = weights

    weights_df = pd.DataFrame(portfolio_weights).T.fillna(0.0)
    weights_df.index.name = "date"
    weights_df.to_parquet("data/processed/portfolio_weights.parquet")

    return weights_df