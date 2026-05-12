from __future__ import annotations

import numpy as np
import pandas as pd


def build_monthly_weights(
    scores: pd.DataFrame,
    prices: pd.DataFrame,
    top_n: int = 3,
) -> pd.DataFrame:
    """Select top scored assets at each month end and hold equal weights next month."""
    rebalance_scores = scores.resample("ME").last().dropna(how="all")
    weights = pd.DataFrame(np.nan, index=prices.index, columns=prices.columns, dtype="float64")

    for date, row in rebalance_scores.iterrows():
        available = row.dropna().sort_values(ascending=False)
        selected = available.head(top_n).index
        if len(selected) == 0:
            continue
        rebalance_index = prices.index.searchsorted(date)
        if rebalance_index >= len(prices.index):
            continue
        rebalance_date = prices.index[rebalance_index]
        weights.loc[rebalance_date, :] = 0.0
        weights.loc[rebalance_date, selected] = 1.0 / len(selected)

    return weights.ffill().fillna(0.0)


def positions_from_weights(weights: pd.DataFrame) -> pd.DataFrame:
    """Return compact position table on dates where holdings change."""
    changed = weights.ne(weights.shift()).any(axis=1)
    records = []
    for date, row in weights.loc[changed].iterrows():
        holdings = row[row > 0].sort_values(ascending=False)
        if holdings.empty:
            continue
        records.append(
            {
                "date": date,
                "holdings": ", ".join(f"{ticker} {weight:.1%}" for ticker, weight in holdings.items()),
            }
        )
    return pd.DataFrame(records)
