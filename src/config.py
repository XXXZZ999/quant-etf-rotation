from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
REPORTS_DIR = PROJECT_ROOT / "reports"

DEFAULT_TICKERS = ["SPY", "QQQ", "IWM", "TLT", "GLD", "XLE", "XLK"]
BENCHMARK = "SPY"

