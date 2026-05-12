from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class MarketDataConfig:
    tickers: list[str]
    start: str = "2015-01-01"
    end: str | None = None
    cache_path: Path | None = None
    use_demo_data: bool = False


def load_prices(config: MarketDataConfig) -> pd.DataFrame:
    """Load adjusted close prices from cache, yfinance, or deterministic demo data."""
    if config.cache_path and config.cache_path.exists():
        prices = pd.read_csv(config.cache_path, index_col=0, parse_dates=True)
        return _clean_prices(prices, config.tickers)

    if not config.use_demo_data:
        try:
            prices = _download_yfinance(config.tickers, config.start, config.end)
            prices = _clean_prices(prices, config.tickers)
            if config.cache_path:
                config.cache_path.parent.mkdir(parents=True, exist_ok=True)
                prices.to_csv(config.cache_path)
            return prices
        except Exception as exc:
            print(f"Could not download market data, falling back to demo data: {exc}")

    prices = generate_demo_prices(config.tickers, config.start, config.end)
    if config.cache_path:
        config.cache_path.parent.mkdir(parents=True, exist_ok=True)
        prices.to_csv(config.cache_path)
    return prices


def _download_yfinance(tickers: list[str], start: str, end: str | None) -> pd.DataFrame:
    import yfinance as yf

    raw = yf.download(
        tickers=tickers,
        start=start,
        end=end,
        auto_adjust=True,
        progress=False,
        group_by="column",
    )
    if raw.empty:
        raise ValueError("yfinance returned an empty dataset")
    if isinstance(raw.columns, pd.MultiIndex):
        prices = raw["Close"]
    else:
        prices = raw[["Close"]].rename(columns={"Close": tickers[0]})
    return prices


def generate_demo_prices(
    tickers: list[str],
    start: str = "2015-01-01",
    end: str | None = None,
    seed: int = 42,
) -> pd.DataFrame:
    """Create realistic-enough synthetic ETF prices for offline demos and tests."""
    dates = pd.bdate_range(start=start, end=end or pd.Timestamp.today().normalize())
    rng = np.random.default_rng(seed)

    annual_drifts = np.array([0.09, 0.11, 0.08, 0.035, 0.055, 0.075, 0.12])[: len(tickers)]
    annual_vols = np.array([0.17, 0.22, 0.24, 0.13, 0.16, 0.27, 0.23])[: len(tickers)]
    market = rng.normal(0, 0.006, size=len(dates))

    prices = {}
    for i, ticker in enumerate(tickers):
        drift = annual_drifts[i] / 252
        vol = annual_vols[i] / np.sqrt(252)
        idiosyncratic = rng.normal(0, vol, size=len(dates))
        cycle = 0.0008 * np.sin(np.linspace(0, 10 * np.pi, len(dates)) + i)
        returns = drift + 0.45 * market + idiosyncratic + cycle
        prices[ticker] = 100 * np.exp(np.cumsum(returns))

    return pd.DataFrame(prices, index=dates)


def _clean_prices(prices: pd.DataFrame, tickers: list[str]) -> pd.DataFrame:
    prices = prices.copy()
    prices.index = pd.to_datetime(prices.index)
    prices = prices.sort_index()
    prices = prices.reindex(columns=tickers)
    prices = prices.ffill().dropna(how="all")
    return prices.dropna(axis=1, how="any")
