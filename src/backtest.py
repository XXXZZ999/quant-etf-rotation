from __future__ import annotations

import numpy as np
import pandas as pd


def run_backtest(
    prices: pd.DataFrame,
    weights: pd.DataFrame,
    benchmark: str = "SPY",
    transaction_cost_bps: float = 5.0,
) -> dict[str, pd.Series | pd.DataFrame]:
    returns = prices.pct_change().fillna(0.0)
    aligned_weights = weights.reindex(returns.index).ffill().fillna(0.0)

    held_weights = aligned_weights.shift(1).fillna(0.0)
    gross_returns = (held_weights * returns).sum(axis=1)

    turnover = aligned_weights.diff().abs().sum(axis=1).fillna(0.0)
    costs = turnover * (transaction_cost_bps / 10_000)
    strategy_returns = gross_returns - costs

    benchmark_returns = returns[benchmark] if benchmark in returns else returns.iloc[:, 0]
    equity = (1 + strategy_returns).cumprod()
    benchmark_equity = (1 + benchmark_returns).cumprod()

    return {
        "returns": strategy_returns,
        "benchmark_returns": benchmark_returns,
        "equity": equity,
        "benchmark_equity": benchmark_equity,
        "weights": aligned_weights,
        "turnover": turnover,
        "costs": costs,
    }


def performance_metrics(
    returns: pd.Series,
    benchmark_returns: pd.Series | None = None,
    periods_per_year: int = 252,
) -> pd.Series:
    returns = returns.dropna()
    equity = (1 + returns).cumprod()
    total_return = equity.iloc[-1] - 1
    years = len(returns) / periods_per_year
    annual_return = (1 + total_return) ** (1 / years) - 1 if years > 0 else np.nan
    annual_vol = returns.std() * np.sqrt(periods_per_year)
    sharpe = annual_return / annual_vol if annual_vol != 0 else np.nan
    drawdown = equity / equity.cummax() - 1

    metrics = {
        "Total Return": total_return,
        "Annual Return": annual_return,
        "Annual Volatility": annual_vol,
        "Sharpe Ratio": sharpe,
        "Max Drawdown": drawdown.min(),
        "Win Rate": (returns > 0).mean(),
    }

    if benchmark_returns is not None:
        benchmark_returns = benchmark_returns.reindex(returns.index).dropna()
        benchmark_equity = (1 + benchmark_returns).cumprod()
        benchmark_total = benchmark_equity.iloc[-1] - 1
        benchmark_annual = (1 + benchmark_total) ** (1 / years) - 1 if years > 0 else np.nan
        metrics["Benchmark Annual Return"] = benchmark_annual
        metrics["Annual Excess Return"] = annual_return - benchmark_annual

    return pd.Series(metrics)


def drawdown_series(equity: pd.Series) -> pd.Series:
    return equity / equity.cummax() - 1
