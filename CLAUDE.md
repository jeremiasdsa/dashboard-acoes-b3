# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A single-page Streamlit dashboard for comparing Brazilian B3 stocks (ITUB4, PETR4, VALE3) from 2025 onward. Data is fetched live from Yahoo Finance via `yfinance`.

## Commands

```bash
# Activate virtual environment
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

## Architecture

The entire application lives in `app.py`. There are no modules, pages, or backend services.

**Data flow:**
1. `load_data()` — cached for 1 hour (`@st.cache_data(ttl=3600)`), downloads OHLCV data via `yf.download()` and returns two DataFrames: `close` and `volume`, both indexed by date with ticker short names as columns.
2. Sidebar checkboxes filter the active tickers before all calculations run.
3. Derived series (daily returns, cumulative returns base-100, 21-day rolling volatility) are computed inline from the filtered `close` DataFrame.
4. Five Streamlit tabs render the charts using Plotly Express/Graph Objects.

**Key detail:** `yf.download()` returns a MultiIndex DataFrame; `app.py` slices `["Close"]` and `["Volume"]` then renames columns from Yahoo ticker symbols (e.g., `ITUB4.SA`) to display names (`ITUB4`).

## Git Workflow

Commit every change made to the repository. Each logical change (bug fix, new feature, config update, etc.) must result in a separate commit with a clear message describing the purpose of the change. Do not batch unrelated changes into a single commit.

## Adding a New Ticker

1. Add an entry to the `TICKERS` dict at the top of `app.py` — key is the display name, value is the Yahoo Finance symbol (e.g., `"BBAS3": "BBAS3.SA"`).
2. No other changes needed; the sidebar, metrics, and all charts are driven dynamically from `selected`.
