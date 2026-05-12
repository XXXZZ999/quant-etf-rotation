# ETF 多因子轮动回测系统

这是一个适合写入简历的量化项目：基于 Python 构建 ETF 多因子轮动策略，完成数据获取、因子计算、月度调仓、交易成本模拟、绩效评估和可视化报告输出。

## 策略思路

资产池默认使用：

`SPY, QQQ, IWM, TLT, GLD, XLE, XLK`

每月末计算两个因子：

- 动量因子：过去 60 个交易日收益率
- 低波动因子：过去 20 个交易日收益率标准差，波动越低得分越高

综合评分：

```text
score = 0.7 * momentum_rank + 0.3 * low_volatility_rank
```

每月选择评分最高的前 3 个 ETF，等权持有，并加入交易成本模拟。

## 快速运行

本项目支持离线 demo 数据，方便在没有网络或没有安装 `yfinance` 的情况下展示完整流程。

```bash
python3 main.py --demo
```

输出文件会生成在 `reports/`：

- `metrics.csv`：年化收益、夏普比率、最大回撤等指标
- `factor_scores.csv`：每日因子得分
- `weights.csv`：每日组合权重
- `positions.csv`：调仓持仓记录
- `latest_factor_snapshot.csv`：最近一期因子排名
- `equity_curve.png`：策略与基准净值曲线
- `drawdown_curve.png`：回撤曲线
- `portfolio_weights.png`：组合权重变化

## 使用真实行情

安装依赖后可以尝试下载 Yahoo Finance 行情：

```bash
pip install -r requirements.txt
python3 main.py --refresh-cache
```

如果下载失败，程序会自动切换到 demo 数据。

## 可选 Dashboard

安装依赖后运行：

```bash
streamlit run app.py
```

Dashboard 支持调整资产池、动量窗口、波动率窗口、持仓数量和交易成本。

## 项目结构

```text
.
├── app.py
├── main.py
├── requirements.txt
├── data/
├── reports/
└── src/
    ├── backtest.py
    ├── config.py
    ├── data_loader.py
    ├── factors.py
    ├── strategy.py
    └── visualization.py
```

## 简历描述

独立开发 ETF 多因子轮动回测系统，基于 Python 完成多资产行情数据处理、动量与低波动因子构建、月度调仓、交易成本模拟和绩效评估。策略每月选择综合因子得分最高的 ETF 组合等权持有，并与 SPY 基准对比，输出年化收益率、最大回撤、夏普比率、胜率等指标，同时生成净值曲线、回撤曲线和持仓变化图表。

## 面试讲法

这个项目重点不是追求一个神奇收益率，而是展示完整量化研究流程。我在每个月调仓日只使用历史窗口内的数据计算因子，避免未来函数；同时加入交易成本和基准对比，用年化收益、最大回撤、夏普比率和超额收益评估策略质量。后续可以继续加入样本外测试、参数敏感性分析、IC / Rank IC 分析和风险平价仓位控制。
