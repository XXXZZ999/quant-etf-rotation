from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[1] / ".matplotlib"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .backtest import drawdown_series


def save_report_charts(
    equity: pd.Series,
    benchmark_equity: pd.Series,
    weights: pd.DataFrame,
    output_dir: Path,
) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "equity": output_dir / "equity_curve.png",
        "drawdown": output_dir / "drawdown_curve.png",
        "weights": output_dir / "portfolio_weights.png",
    }

    plt.style.use("seaborn-v0_8-whitegrid")

    fig, ax = plt.subplots(figsize=(11, 6))
    equity.plot(ax=ax, label="Strategy", linewidth=2)
    benchmark_equity.reindex(equity.index).plot(ax=ax, label="Benchmark", linewidth=2)
    ax.set_title("ETF Rotation Strategy vs Benchmark")
    ax.set_ylabel("Growth of $1")
    ax.legend()
    fig.tight_layout()
    fig.savefig(paths["equity"], dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 4))
    drawdown_series(equity).plot(ax=ax, label="Strategy Drawdown", color="#b23a48")
    ax.set_title("Strategy Drawdown")
    ax.set_ylabel("Drawdown")
    ax.yaxis.set_major_formatter(lambda x, _: f"{x:.0%}")
    fig.tight_layout()
    fig.savefig(paths["drawdown"], dpi=160)
    plt.close(fig)

    monthly_weights = weights.resample("ME").last()
    fig, ax = plt.subplots(figsize=(11, 5))
    monthly_weights.plot.area(ax=ax, linewidth=0)
    ax.set_title("Monthly Portfolio Weights")
    ax.set_ylabel("Weight")
    ax.yaxis.set_major_formatter(lambda x, _: f"{x:.0%}")
    ax.legend(loc="center left", bbox_to_anchor=(1, 0.5))
    fig.tight_layout()
    fig.savefig(paths["weights"], dpi=160)
    plt.close(fig)

    return paths
