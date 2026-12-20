# Portfolio Performance Attribution
**Taha Chouk | Quantitative Finance Lab - Project 07**

Why did a portfolio outperform its benchmark? This Python implementation reproduces the 2025 FX backtest from Project 04 and decomposes the realized active return into currency allocation and incremental trading-cost contributions, using exact multi-period Carino linking.

![Calculated attribution results](results/attribution.svg)

## Run

    py -3.12 -m pip install -r requirements.txt
    py -3.12 -m unittest -v
    py -3.12 run.py

On macOS/Linux replace py -3.12 with python3. All inputs are included; no API key or internet necessary.

## Data

Matched historical EUR, GBP and JPY exchange rate returns in USD from the Federal Reserve H.10 series via FRED, 2024-2025. The 250 matched 2025 observations are evaluated against monthly equal-weight allocations. Alternative strategies use the exact hypothetical monthly weights generated without look-ahead by [Project 04](https://github.com/TC-balladeer/multi-asset-portfolio-optimizer). See [source data](data/SOURCES.md).

## Method

1. Reconstruct each strategy and equal-weight benchmark using target weights at the published rebalancing dates and subsequent drift between rebalances.
2. Apply the same 5 bp one-way turnover cost as Project 04; initial establishment free. Portfolio net return equals (1 - trading cost) times (1 + gross return) minus 1.
3. Brinson-Fachler-style allocation effect for each currency = (portfolio weight - benchmark weight) times (currency return - gross benchmark return). As each group contains the same instrument on both sides, selection and interaction are zero by definition.
4. Incremental cost contribution = negative portfolio trading charge on gross wealth plus positive benchmark trading charge on gross wealth. Daily allocation and cost effects sum to the exact difference in net returns.
5. The Carino coefficient for a day is the change in log wealth divided by the simple active return; when returns coincide, use the continuous limit 1 / (1 + benchmark return). Scale each effect by the daily coefficient divided by the full-period coefficient and sum. Linked effects reconcile to the difference between portfolio and benchmark compounded returns.

## 2025 empirical results (percentage points)

| Strategy | EUR allocation | GBP allocation | JPY allocation | Incremental costs | Total active return |
|---|---:|---:|---:|---:|---:|
| Black-Litterman | +2.241 | -0.159 | +0.206 | -0.002 | +2.287 |
| Mean-CVaR | +1.319 | -0.475 | +1.722 | -0.053 | +2.513 |
| Risk parity | +0.062 | +0.014 | +0.291 | -0.003 | +0.364 |

The results indicate that JPY allocation made the largest contribution to Mean-CVaR's excess return, while the EUR allocation effect dominated the Black-Litterman strategy. The transaction-cost effect was most negative for Mean-CVaR. These are sample-specific observations, not proof of persistent alpha. Figures rounded independently; exact unrounded results are in the CSV.

## Tests and reconciliation

Eleven automated checks passed: observation count, monthly targets, 750 strategy-day attribution rows, daily identity, compounded-period identity, same-return limit, zero trading cost, reference backtest reproduction, and invalid input handling. All three terminal wealth calculations match Project 04 to 12 decimal places. Linked attribution residuals are below 2e-15 in decimal return units.

## Limitations

This is allocation attribution for three FX instruments, not stock selection or a causal multi-factor alpha model. Weights and cost assumptions are hypothetical; exchange quotes are actual historical indicative rates. Excludes currency interest/carry, real bid-ask execution, taxes, and market impact. One test year cannot establish future performance. The source weights were built from rolling historical estimates, not chosen after observing each day's returns.
