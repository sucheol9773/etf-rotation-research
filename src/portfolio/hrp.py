import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import squareform


def cov_to_corr(cov: pd.DataFrame) -> pd.DataFrame:
    """
    covariance matrix -> correlation matrix
    """
    std = np.sqrt(np.diag(cov))
    outer_std = np.outer(std, std)

    corr = cov / outer_std
    corr = pd.DataFrame(corr, index=cov.index, columns=cov.columns)

    # 수치오차 보정
    corr = corr.clip(-1, 1)

    return corr


def correl_dist(corr: pd.DataFrame) -> pd.DataFrame:
    """
    correlation -> distance
    """
    dist = np.sqrt((1 - corr) / 2)
    dist = pd.DataFrame(dist, index=corr.index, columns=corr.columns)

    # 수치오차로 인한 비대칭 보정
    dist = (dist + dist.T) / 2

    # 대각선 0 고정
    np.fill_diagonal(dist.values, 0)

    return dist


def get_quasi_diag(link: np.ndarray) -> list:
    link = link.astype(int)
    sort_ix = pd.Series([link[-1, 0], link[-1, 1]])

    num_items = link[-1, 3]

    while sort_ix.max() >= num_items:
        sort_ix.index = range(0, sort_ix.shape[0] * 2, 2)

        df0 = sort_ix[sort_ix >= num_items]

        i = df0.index
        j = df0.values - num_items

        sort_ix[i] = link[j, 0]
        df1 = pd.Series(link[j, 1], index=i + 1)

        sort_ix = pd.concat([sort_ix, df1])
        sort_ix = sort_ix.sort_index()
        sort_ix.index = range(sort_ix.shape[0])

    return sort_ix.tolist()


def hrp_weights(cov: pd.DataFrame) -> pd.Series:
    """
    simplified HRP weights
    """
    if cov.shape[0] < 2:
        return pd.Series([1.0], index=cov.index)

    # covariance -> correlation
    corr = cov_to_corr(cov)

    # NaN 제거 / 수치 안정화
    corr = corr.replace([np.inf, -np.inf], np.nan)
    corr = corr.fillna(0)

    # 대칭 보정
    corr = (corr + corr.T) / 2
    np.fill_diagonal(corr.values, 1.0)

    # distance matrix
    dist = correl_dist(corr)

    # scipy linkage는 condensed distance 필요
    condensed_dist = squareform(dist.values, checks=False)

    link = linkage(condensed_dist, method="single")

    sort_ix = get_quasi_diag(link)
    sorted_assets = corr.index[sort_ix]

    cov = cov.loc[sorted_assets, sorted_assets]

    # 간단 버전: inverse variance weights
    ivp = 1 / np.diag(cov)
    ivp = ivp / ivp.sum()

    weights = pd.Series(ivp, index=sorted_assets)

    return weights