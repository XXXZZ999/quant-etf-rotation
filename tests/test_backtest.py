import unittest

import pandas as pd

from src.backtest import performance_metrics, run_backtest
from src.data_loader import generate_demo_prices
from src.factors import calculate_factor_scores
from src.strategy import build_monthly_weights


class BacktestTest(unittest.TestCase):
    def test_demo_backtest_runs_end_to_end(self):
        tickers = ["SPY", "QQQ", "TLT", "GLD"]
        prices = generate_demo_prices(tickers, start="2020-01-01", end="2022-12-31")
        scores = calculate_factor_scores(prices)
        weights = build_monthly_weights(scores, prices, top_n=2)
        result = run_backtest(prices, weights, benchmark="SPY")
        metrics = performance_metrics(result["returns"], result["benchmark_returns"])

        self.assertIsInstance(metrics, pd.Series)
        self.assertIn("Sharpe Ratio", metrics.index)
        self.assertGreater(result["equity"].iloc[-1], 0)
        self.assertLessEqual(weights.sum(axis=1).max(), 1.0)


if __name__ == "__main__":
    unittest.main()
