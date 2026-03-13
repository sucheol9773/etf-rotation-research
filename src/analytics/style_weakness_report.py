import numpy as np
import pandas as pd


def _annualized_return(returns: pd.Series, periods_per_year: int = 12) -> float:
    returns = returns.dropna()

    if len(returns) == 0:
        return np.nan
    
    total = (1 + returns).prod()
    years = len(returns) / periods_per_year

    if years == 0:
        return np.nan
    
    return total ** (1 / years) - 1


def _annualized_volatility(returns: pd.Series, periods_per_year: int = 12) -> float:
    returns = returns.dropna()

    if len(returns) == 0:
        return np.nan
    
    return returns.std() * np.sqrt(periods_per_year)


def _sharpe_ratio(returns: pd.Series, periods_per_year: int = 12) -> float:
    returns = returns.dropna()

    if len(returns) == 0 or returns.std() == 0:
        return np.nan
    
    return returns.mean() / returns.std() * np.sqrt(periods_per_year)


def _max_drawdown(nav: pd.Series) -> float:
    nav = nav.dropna()

    if len(nav) == 0:
        return np.nan
    
    running_max = nav.cummax()
    dd = nav / running_max - 1

    return dd.min()


def _summarize_subset(label: str, strat_ret: pd.Series, spy_ret: pd.Series) -> dict:
    strat_ret = strat_ret.dropna()
    spy_ret = spy_ret.dropna()

    aligned = pd.concat([strat_ret, spy_ret], axis=1).dropna()
    aligned.columns = ["strategy", "spy"]

    if len(aligned) == 0:
        return {
            "label": label,
            "months": 0,
            "strategy_cagr": np.nan,
            "strategy_vol": np.nan,
            "strategy_sharpe": np.nan,
            "strategy_mdd": np.nan,
            "spy_cagr": np.nan,
            "spy_vol": np.nan,
            "spy_sharpe": np.nan,
            "spy_mdd": np.nan,
            "avg_strategy_return": np.nan,
            "avg_spy_return": np.nan,
            "avg_excess_return": np.nan,
            "win_rate_vs_spy": np.nan,
        }

    strat_nav = (1 + aligned["strategy"]).cumprod()
    spy_nav = (1 + aligned["spy"]).cumprod()

    return {
        "label": label,
        "months": len(aligned),
        "strategy_cagr": _annualized_return(aligned["strategy"]),
        "strategy_vol": _annualized_volatility(aligned["strategy"]),
        "strategy_sharpe": _sharpe_ratio(aligned["strategy"]),
        "strategy_mdd": _max_drawdown(strat_nav),
        "spy_cagr": _annualized_return(aligned["spy"]),
        "spy_vol": _annualized_volatility(aligned["spy"]),
        "spy_sharpe": _sharpe_ratio(aligned["spy"]),
        "spy_mdd": _max_drawdown(spy_nav),
        "avg_strategy_return": aligned["strategy"].mean(),
        "avg_spy_return": aligned["spy"].mean(),
        "avg_excess_return": (aligned["strategy"] - aligned["spy"]).mean(),
        "win_rate_vs_spy": (aligned["strategy"] > aligned["spy"]).mean(),
    }


def run_style_weakness_report(
    backtest_path: str = "data/processed/backtest_results.parquet",
    returns_path: str = "data/processed/returns/returns.parquet",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    bt = pd.read_parquet(backtest_path).copy()
    bt.index = pd.to_datetime(bt.index)

    rets = pd.read_parquet(returns_path).copy()
    rets.index = pd.to_datetime(rets.index)

    needed = ["SPY", "SMH", "QQQ", "IWF"]
    missing = [c for c in needed if c not in rets.columns]

    if missing:
        raise ValueError(f"Missing columns in returns data: {missing}")

    monthly = (1 + rets[needed]).resample("ME").prod() - 1

    merged = bt[["net_return", "benchmark_return"]].copy()
    merged = merged.join(monthly, how="inner")

    smh_weak = merged["SMH"] < merged["SPY"]
    qqq_weak = merged["QQQ"] < merged["SPY"]
    iwf_weak = merged["IWF"] < merged["SPY"]

    any_growth_weak = smh_weak | qqq_weak | iwf_weak
    all_growth_weak = smh_weak & qqq_weak & iwf_weak

    rows = []
    rows.append(
        _summarize_subset(
            "SMH < SPY months",
            merged.loc[smh_weak, "net_return"],
            merged.loc[smh_weak, "benchmark_return"],
        )
    )
    rows.append(
        _summarize_subset(
            "QQQ < SPY months",
            merged.loc[qqq_weak, "net_return"],
            merged.loc[qqq_weak, "benchmark_return"],
        )
    )
    rows.append(
        _summarize_subset(
            "IWF < SPY months",
            merged.loc[iwf_weak, "net_return"],
            merged.loc[iwf_weak, "benchmark_return"],
        )
    )
    rows.append(
        _summarize_subset(
            "ANY of SMH/QQQ/IWF < SPY",
            merged.loc[any_growth_weak, "net_return"],
            merged.loc[any_growth_weak, "benchmark_return"],
        )
    )
    rows.append(
        _summarize_subset(
            "ALL of SMH/QQQ/IWF < SPY",
            merged.loc[all_growth_weak, "net_return"],
            merged.loc[all_growth_weak, "benchmark_return"],
        )
    )

    report = pd.DataFrame(rows)
    report.to_parquet("data/processed/style_weakness_report.parquet")

    flags = merged[["net_return", "benchmark_return", "SPY", "SMH", "QQQ", "IWF"]].copy()
    flags["smh_weak"] = smh_weak
    flags["qqq_weak"] = qqq_weak
    flags["iwf_weak"] = iwf_weak
    flags["any_growth_weak"] = any_growth_weak
    flags["all_growth_weak"] = all_growth_weak
    flags.to_parquet("data/processed/style_weakness_flags.parquet")

    return report, flags