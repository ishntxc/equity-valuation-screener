# Equity ratio screener

Python script that pulls live Yahoo Finance data via `yfinance` for a 10-ticker watchlist (`APH`, `CB`, `INTC`, `META`, `PANW`, `FICO`, `TTWO`, `MDB`, `XLK`, `SPCX`), standardizes core valuation and balance-sheet ratios, exports `screener_output.csv`, and plots `EV/EBITDA` against `ROE`.

![Valuation vs ROE](valuation_vs_roe.png)

## Outputs

* `screener_output.csv`: `Ticker`, `Type`, `Name`, `Sector`, `Price`, `P/E`, `EV/EBITDA`, `ROE (%)`, `Debt/Equity (x)`, and `FCF Yield (%)`, rounded to 2 decimal places.
* `valuation_vs_roe.png`: Scatter plot of `EV/EBITDA` against `ROE (%)` across operating equities with dashed median crosshairs and run date.

## How to run

```bash
pip install -r requirements.txt
python screener.py
```

Edit `TICKERS` in `screener.py` to screen another watchlist.

## Methodology and data limits

* Yahoo Finance returns `debtToEquity` in percentage points (`103.47` means `103.47%`). The script divides by `100` to report `x` multiples (`1.03` for `APH`, `0.33` for `CB`).
* The CSV contains 9 `EQUITY` rows and 1 ETF row: `XLK` stays tagged as `ETF` and is excluded from equity median calculations and the scatter plot. `SPCX` (`Space Exploration Technologies`) and `FICO` stay tagged as `EQUITY`; both are omitted from the scatter plot because Yahoo Finance returns blank `ROE (%)` values (and blank `Debt/Equity (x)` for `FICO`, typical when share buybacks create negative book equity).
* `CB` (Chubb Limited) is an insurer where policy float distorts industrial ratios, so `P/E` and `P/B` frame its valuation better than `EV/EBITDA` or corporate `FCF Yield`.
* `yfinance` endpoints occasionally return `NaN` (for example, trailing `P/E` during negative earnings) or alter field names. Cross-check figures against SEC 10-K/10-Q filings before making investment decisions.