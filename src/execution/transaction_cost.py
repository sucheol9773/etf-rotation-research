import pandas as pd

def calculate_transaction_costs(weights: pd.DataFrame, cost_rate: float = 0.002) -> pd.Series:
    # weight 변화량 = turnover
    weight_change = weights.diff().abs()

    # 첫 번째 행: 모든 weight 진입 비용 반영
    weight_change.iloc[0] = weights.iloc[0].abs()

    # turnover 합산
    turnover = weight_change.sum(axis=1)

    # transaction cost 계산
    costs = turnover * cost_rate

    # Series 이름 지정
    costs.name = "cost"

    return costs