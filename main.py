from __future__ import annotations

import argparse

import pandas as pd

from src.backtest import performance_metrics, run_backtest
from src.config import BENCHMARK, DATA_DIR, DEFAULT_TICKERS, REPORTS_DIR
from src.data_loader import MarketDataConfig, load_prices
from src.factors import calculate_factor_scores, factor_snapshot
from src.strategy import build_monthly_weights, positions_from_weights
from src.visualization import save_report_charts


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="ETF multi-factor rotation backtest")
    parser.add_argument("--start", default="2015-01-01")
    parser.add_argument("--end", default=None)
    parser.add_argument("--tickers", nargs="+", default=DEFAULT_TICKERS)
    parser.add_argument("--benchmark", default=BENCHMARK)
    parser.add_argument("--top-n", type=int, default=3)
    parser.add_argument("--momentum-window", type=int, default=60)
    parser.add_argument("--volatility-window", type=int, default=20)
    parser.add_argument("--transaction-cost-bps", type=float, default=5.0)
    parser.add_argument("--demo", action="store_true", help="Use deterministic demo data")
    parser.add_argument("--refresh-cache", action="store_true", help="Ignore cached price data")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    prices = load_prices(
        MarketDataConfig(
            tickers=args.tickers,
            start=args.start,
            end=args.end,
            cache_path=None if args.refresh_cache else DATA_DIR / "prices.csv",
            use_demo_data=args.demo,
        )
    )
    scores = calculate_factor_scores(
        prices,
        momentum_window=args.momentum_window,
        volatility_window=args.volatility_window,
    )
    weights = build_monthly_weights(scores, prices, top_n=args.top_n)
    result = run_backtest(
        prices,
        weights,
        benchmark=args.benchmark,
        transaction_cost_bps=args.transaction_cost_bps,
    )
    metrics = performance_metrics(result["returns"], result["benchmark_returns"])
    positions = positions_from_weights(result["weights"])
    latest_snapshot = factor_snapshot(
        prices,
        scores.index[-1],
        momentum_window=args.momentum_window,
        volatility_window=args.volatility_window,
    )

    prices.to_csv(DATA_DIR / "prices.csv")
    scores.to_csv(REPORTS_DIR / "factor_scores.csv")
    result["weights"].to_csv(REPORTS_DIR / "weights.csv")
    positions.to_csv(REPORTS_DIR / "positions.csv", index=False)
    metrics.to_frame("value").to_csv(REPORTS_DIR / "metrics.csv")
    latest_snapshot.to_csv(REPORTS_DIR / "latest_factor_snapshot.csv")
    chart_paths = save_report_charts(
        result["equity"],
        result["benchmark_equity"],
        result["weights"],
        REPORTS_DIR,
    )

    print("\nETF Rotation Backtest Complete")
    print("=" * 36)
    formatted_metrics = pd.Series(
        {
            name: f"{value:.2f}" if "Ratio" in name else f"{value:.2%}"
            for name, value in metrics.items()
        }
    )
    print(formatted_metrics.to_string())
    print("\nLatest factor ranking:")
    print(latest_snapshot.round(4).to_string())
    print("\nGenerated files:")
    for path in [
        REPORTS_DIR / "metrics.csv",
        REPORTS_DIR / "factor_scores.csv",
        REPORTS_DIR / "weights.csv",
        REPORTS_DIR / "positions.csv",
        REPORTS_DIR / "latest_factor_snapshot.csv",
        *chart_paths.values(),
    ]:
        print(f"- {path}")


if __name__ == "__main__":
    main()
