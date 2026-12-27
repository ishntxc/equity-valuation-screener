# Equity Valuation Screener

This Python script pulls the live market and financial data from Yahoo Finance (`yfinance`) for 10 operating companies across 7 sectors: `APH`, `META`, `MSFT`, `GOOGL`, `AMZN`, `COST`, `WMT`, `JNJ`, `XOM`, and `NEE`. It shows five valuation and balance sheet ratios, saves them to `screener_output.csv`, and plots `EV/EBITDA` against `ROE (%)`.

![Valuation vs ROE](valuation_vs_roe.png)

## Outputs

* `screener_output.csv`: 

Columns for `Ticker`, `Type`, `Name`, `Sector`, `Price`, `P/E`, `EV/EBITDA`, `ROE (%)`, `Debt/Equity (x)`, and `FCF Yield (%)`, rounded to 2 decimal places

* `valuation_vs_roe.png`:

 Log scale scatter plot of `EV/EBITDA` against `ROE (%)`, marked with dashed median lines, a `0%` ROE baseline, the plotted company count, and a UTC run date


## How to run

```bash
pip install -r requirements.txt
python screener.py
```

To screen a different group of stocks, edit the `TICKERS` list near the top of `screener.py` and run the script again

## How to read the chart

* **TOP LEFT (lower multiple, higher ROE):**

Companies earning stronger returns on shareholder equity at a cheaper operating multiple than the group median

* **BOTTOM RIGHT (higher multiple, lower ROE):**

Companies priced high relative to current operating profit, reflecting market expectations for stronger earnings later on

* **Log x-axis:** 

Equal distance represents proportional jumps 
(`10x` to `20x` takes the same horizontal space as `20x` to `40x`), keeping cheaper and pricier stocks readable on the same grid

## Notes and data limits


* **DEBT/EQUITY SCALING:**

Yahoo Finance reports `debtToEquity` in percentage points (`103.47` means `103.47%`). The script divides by `100` so the CSV uses standard multiples (`1.03x` for `APH`).

* **SECTOR AND ETF CATEGORIZATION:**

 All 10 default tickers are operating equities with positive `EV/EBITDA` and positive `ROE (%)`. 
 
 If you add ETFs, the script keeps them in the CSV and leaves them out of equity medians and the plot. 
 
 If you add `Financial Services` stocks like banks or insurers, they plot as amber diamonds because deposits and insurance float distort normal `EV/EBITDA` comparisons

* **HEAVY SPENDING AND SKEWED P/E:**

 Large capital expenditures can push the free cash flow towards negative even when a company stays profitable
 
 One-time charges or non operating gains can also separate `P/E` from `EV/EBITDA`, such as `JNJ` (`P/E 38.87` vs. `EV/EBITDA 18.67`).

* **DATA LIMITATIONS:** 

`yfinance` reads unofficial Yahoo Finance endpoints that occasionally return blanks or rename fields. 

Check figures against official SEC 10-K and 10-Q filings before quoting them in stock research


Please feel free to send any critiques and improvements. Will be greatly appreciated.
