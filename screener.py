from datetime import datetime, timezone
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import yfinance as yf

TICKERS = [
    "APH",
    "META",
    "MSFT",
    "GOOGL",
    "AMZN",
    "COST",
    "WMT",
    "JNJ",
    "XOM",
    "NEE",
]

ETF_TICKERS = set()

METRIC_COLS = [
    "P/E",
    "EV/EBITDA",
    "ROE (%)",
    "Debt/Equity (x)",
    "FCF Yield (%)",
]


def fetch_metrics(tickers):
    rows = []
    for symbol in tickers:
        try:
            info = yf.Ticker(symbol).info or {}
            quote_type = (
                "ETF"
                if symbol in ETF_TICKERS or info.get("quoteType") == "ETF"
                else (info.get("quoteType") or "EQUITY")
            )
            sector = info.get("sector") or ("ETF" if quote_type == "ETF" else "N/A")
            price = info.get("currentPrice")
            if price is None:
                price = info.get("regularMarketPrice")

            market_cap = info.get("marketCap")
            fcf = info.get("freeCashflow")
            fcf_yield = (
                (fcf / market_cap) * 100
                if (fcf is not None and market_cap is not None and market_cap > 0)
                else None
            )

            roe = info.get("returnOnEquity")
            debt_to_equity = info.get("debtToEquity")

            rows.append({
                "Ticker": symbol,
                "Type": quote_type,
                "Name": (info.get("shortName") or symbol).strip(),
                "Sector": sector,
                "Price": price,
                "P/E": info.get("trailingPE"),
                "EV/EBITDA": info.get("enterpriseToEbitda"),
                "ROE (%)": (roe * 100) if roe is not None else None,
                "Debt/Equity (x)": (
                    debt_to_equity / 100 if debt_to_equity is not None else None
                ),
                "FCF Yield (%)": fcf_yield,
            })
        except Exception as err:
            print(f"Skipping {symbol}: {err}")

    if not rows:
        return pd.DataFrame()

    df = pd.DataFrame(rows)
    for col in ["Price"] + METRIC_COLS:
        series = pd.to_numeric(df[col], errors="coerce")
        series = series.replace([float("inf"), float("-inf")], float("nan"))
        df[col] = series.round(2)
    return df


def save_chart(df):
    equities = df[df["Type"] == "EQUITY"]
    plot_df = equities.dropna(subset=["EV/EBITDA", "ROE (%)"]).copy()
    plot_df = plot_df[plot_df["EV/EBITDA"] > 0]
    if plot_df.empty:
        print("No valid equity EV/EBITDA and ROE data to plot.")
        return

    med_ev = plot_df["EV/EBITDA"].median()
    med_roe = plot_df["ROE (%)"].median()
    dropped = sorted(set(equities["Ticker"]) - set(plot_df["Ticker"]))

    fig, ax = plt.subplots(figsize=(9, 5.5))
    financials = plot_df[plot_df["Sector"] == "Financial Services"]
    other_equities = plot_df[plot_df["Sector"] != "Financial Services"]

    if not other_equities.empty:
        ax.scatter(
            other_equities["EV/EBITDA"],
            other_equities["ROE (%)"],
            s=110,
            color="#1f4e78",
            zorder=3,
        )
    if not financials.empty:
        ax.scatter(
            financials["EV/EBITDA"],
            financials["ROE (%)"],
            s=110,
            marker="D",
            color="#d97706",
            label="Financial Services",
            zorder=3,
        )

    offsets = {
        "META": (-8, -3),
        "MSFT": (-8, 6),
        "AMZN": (-8, -3),
    }
    for _, row in plot_df.iterrows():
        ticker = row["Ticker"]
        dx, dy = offsets.get(ticker, (7, 4))
        ha = "right" if dx < 0 else "left"
        ax.annotate(
            ticker,
            (row["EV/EBITDA"], row["ROE (%)"]),
            xytext=(dx, dy),
            textcoords="offset points",
            ha=ha,
            fontsize=9,
            fontweight="bold",
        )

    ax.set_xscale("log")
    x_min = plot_df["EV/EBITDA"].min()
    x_max = plot_df["EV/EBITDA"].max()
    ax.set_xlim(x_min * 0.75, x_max * 1.4)
    ax.margins(y=0.14)

    ticks = [
        t
        for t in [5, 7, 10, 15, 20, 30, 50, 75, 100, 200, 300, 500]
        if x_min * 0.75 <= t <= x_max * 1.35
    ]
    if ticks:
        ax.set_xticks(ticks)
        ax.set_xticklabels([f"{t}x" for t in ticks])
    ax.minorticks_off()

    ax.axhline(0, color="black", linewidth=0.6, alpha=0.3, zorder=1)
    ax.axvline(
        med_ev,
        color="gray",
        linestyle="--",
        linewidth=1,
        label=f"Median EV/EBITDA ({med_ev:.2f}x, n={len(plot_df)})",
    )
    ax.axhline(
        med_roe,
        color="red",
        linestyle="--",
        linewidth=1,
        label=f"Median ROE ({med_roe:.2f}%, n={len(plot_df)})",
    )

    ax.set_title("Equity Screener: Valuation (EV/EBITDA) vs. Profitability (ROE)")
    ax.set_xlabel("EV/EBITDA (log scale)")
    ax.set_ylabel("ROE (%)")
    ax.legend()
    ax.grid(alpha=0.3)

    excluded_note = (
        f" | Excluded (missing/non-positive): {', '.join(dropped)}" if dropped else ""
    )
    run_date = datetime.now(timezone.utc).strftime("%Y-%m-%d UTC")
    fig.text(
        0.01,
        0.01,
        f"Source: Yahoo Finance (yfinance) | Run date: {run_date} | Equities (n={len(plot_df)}){excluded_note}",
        fontsize=8,
        color="gray",
    )
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig("valuation_vs_roe.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    df = fetch_metrics(TICKERS)
    if df.empty:
        print("No data fetched; existing output files were not changed.")
        raise SystemExit(1)

    df.to_csv("screener_output.csv", index=False)
    save_chart(df)

    display_df = df.copy()
    display_df["Name"] = display_df["Name"].str.slice(0, 20)
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", None)

    print("\n=== Equity Ratio Screener Output ===")
    print(display_df.to_string(index=False))

    equities = df[df["Type"] == "EQUITY"]
    if not equities.empty:
        print("\n=== Operating Equity Medians (ETFs excluded) ===")
        summary = pd.DataFrame({
            "Median": equities[METRIC_COLS].median().round(2),
            "Valid n": equities[METRIC_COLS].notna().sum(),
        })
        print(summary.to_string())
    print("\nSaved: screener_output.csv and valuation_vs_roe.png")