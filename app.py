from __future__ import annotations

import pandas as pd

try:
    import streamlit as st
except ImportError as exc:
    raise SystemExit("Streamlit is not installed. Run: pip install -r requirements.txt") from exc

from src.backtest import performance_metrics, run_backtest
from src.config import BENCHMARK, DEFAULT_TICKERS
from src.data_loader import MarketDataConfig, load_prices
from src.factors import calculate_factor_scores, factor_snapshot
from src.strategy import build_monthly_weights, positions_from_weights


st.set_page_config(page_title="ETF Rotation Backtest", layout="wide")
st.title("ETF Multi-Factor Rotation Backtest")

with st.sidebar:
    tickers = st.multiselect("ETF universe", DEFAULT_TICKERS, default=DEFAULT_TICKERS)
    start = st.date_input("Start date", pd.Timestamp("2015-01-01"))
    top_n = st.slider("Number of holdings", 1, max(1, len(tickers)), min(3, len(tickers)))
    momentum_window = st.slider("Momentum window", 20, 180, 60, step=10)
    volatility_window = st.slider("Volatility window", 10, 90, 20, step=5)
    transaction_cost_bps = st.slider("Transaction cost, bps", 0.0, 30.0, 5.0, step=1.0)
    use_demo = st.checkbox("Use demo data", value=True)

prices = load_prices(
    MarketDataConfig(
        tickers=tickers,
        start=str(start),
        cache_path=None,
        use_demo_data=use_demo,
    )
)
scores = calculate_factor_scores(prices, momentum_window, volatility_window)
weights = build_monthly_weights(scores, prices, top_n)
result = run_backtest(prices, weights, BENCHMARK, transaction_cost_bps)
metrics = performance_metrics(result["returns"], result["benchmark_returns"])

cols = st.columns(4)
for col, name in zip(cols, ["Annual Return", "Sharpe Ratio", "Max Drawdown", "Annual Excess Return"]):
    value = metrics[name]
    col.metric(name, f"{value:.2%}" if "Ratio" not in name else f"{value:.2f}")

chart_data = pd.DataFrame(
    {
        "Strategy": result["equity"],
        "Benchmark": result["benchmark_equity"].reindex(result["equity"].index),
    }
)
st.line_chart(chart_data)

tab1, tab2, tab3 = st.tabs(["Latest factors", "Weights", "Positions"])
with tab1:
    st.dataframe(factor_snapshot(prices, scores.index[-1], momentum_window, volatility_window))
with tab2:
    st.dataframe(result["weights"].resample("ME").last().tail(24))
with tab3:
    st.dataframe(positions_from_weights(result["weights"]).tail(24))

