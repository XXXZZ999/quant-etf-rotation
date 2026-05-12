from __future__ import annotations

import pandas as pd


def calculate_factor_scores(
    prices: pd.DataFrame,
    momentum_window: int = 60,
    volatility_window: int = 20,
    momentum_weight: float = 0.7,
    volatility_weight: float = 0.3,
) -> pd.DataFrame:
    """Score assets by high momentum and low realized volatility."""
    daily_returns = prices.pct_change()
    momentum = prices.pct_change(momentum_window)
    volatility = daily_returns.rolling(volatility_window).std()

    momentum_rank = momentum.rank(axis=1, pct=True)
    low_vol_rank = (-volatility).rank(axis=1, pct=True)
    score = momentum_weight * momentum_rank + volatility_weight * low_vol_rank
    return score.dropna(how="all")


def factor_snapshot(
    prices: pd.DataFrame,
    as_of_date: pd.Timestamp,
    momentum_window: int = 60,
    volatility_window: int = 20,
) -> pd.DataFrame:
    """Return factor values for explainable reporting on a single date."""
    daily_returns = prices.pct_change()
    momentum = prices.pct_change(momentum_window).loc[as_of_date]
    volatility = daily_returns.rolling(volatility_window).std().loc[as_of_date]
    out = pd.DataFrame({"momentum_60d": momentum, "volatility_20d": volatility})
    out["score"] = calculate_factor_scores(
        prices.loc[:as_of_date],
        momentum_window=momentum_window,
        volatility_window=volatility_window,
    ).iloc[-1]
    return out.sort_values("score", ascending=False)
