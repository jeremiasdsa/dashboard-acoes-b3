import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import date

st.set_page_config(page_title="Dashboard Comparativo de Ações 2025", layout="wide")

TICKERS = {
    "ITUB4": "ITUB4.SA",
    "PETR4": "PETR4.SA",
    "VALE3": "VALE3.SA",
    "BBAS3": "BBAS3.SA",
}


@st.cache_data(ttl=3600)
def load_data():
    raw = yf.download(
        list(TICKERS.values()),
        start="2025-01-01",
        end=date.today().isoformat(),
        auto_adjust=True,
    )
    close = raw["Close"]
    volume = raw["Volume"]
    close.columns = [k for k, v in TICKERS.items() if v in close.columns] if set(close.columns) == set(TICKERS.values()) else close.columns
    volume.columns = close.columns

    # Rename columns from ticker symbols to short names
    rename = {v: k for k, v in TICKERS.items()}
    close = close.rename(columns=rename)
    volume = volume.rename(columns=rename)

    return close, volume


# --- Sidebar ---
st.sidebar.title("Filtros")
close_all, volume_all = load_data()

selected = []
for name in TICKERS:
    if st.sidebar.checkbox(name, value=True):
        selected.append(name)

if not selected:
    st.warning("Selecione ao menos um ticker na barra lateral.")
    st.stop()

close = close_all[selected]
volume = volume_all[selected]

# --- Daily returns ---
daily_ret = close.pct_change() * 100

# --- Cumulative return (base 100) ---
cum_ret = (close / close.iloc[0]) * 100

# --- Rolling volatility (21-day std of daily returns) ---
volatility = daily_ret.rolling(21).std()

# --- Header ---
st.title("Dashboard Comparativo de Ações 2025")
st.markdown("Dados históricos de **ITUB4**, **PETR4** e **VALE3** desde 01/01/2025.")

# --- Metric cards ---
cols = st.columns(len(selected))
for col, ticker in zip(cols, selected):
    total_ret = (close[ticker].iloc[-1] / close[ticker].iloc[0] - 1) * 100
    last_day = daily_ret[ticker].iloc[-1]
    avg_vol = volume[ticker].mean()
    col.metric(
        label=ticker,
        value=f"{close[ticker].iloc[-1]:.2f}",
        delta=f"{last_day:+.2f}% hoje",
        help=f"Retorno acumulado 2025: {total_ret:+.2f}% | Volume médio: {avg_vol:,.0f}",
    )

st.divider()

# --- Tabs ---
tab_ret, tab_daily, tab_vol, tab_vola, tab_pie = st.tabs(
    ["Retorno Acumulado", "Variação Diária", "Volume", "Volatilidade", "Volume 2025"]
)

with tab_ret:
    st.subheader("Retorno Acumulado (base 100)")
    fig = px.line(
        cum_ret.reset_index(),
        x="Date",
        y=selected,
        labels={"value": "Índice (base 100)", "Date": "Data", "variable": "Ticker"},
        template="plotly_white",
    )
    fig.update_layout(hovermode="x unified", legend_title="Ticker")
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Todos os ativos normalizados a 100 no primeiro pregão de 2025.")

with tab_daily:
    st.subheader("Variação Diária (%)")
    fig = px.line(
        daily_ret.reset_index(),
        x="Date",
        y=selected,
        labels={"value": "Variação (%)", "Date": "Data", "variable": "Ticker"},
        template="plotly_white",
    )
    fig.update_layout(hovermode="x unified", legend_title="Ticker")
    st.plotly_chart(fig, use_container_width=True)

with tab_vol:
    st.subheader("Volume Negociado por Dia")
    vol_melted = volume.reset_index().melt(id_vars="Date", var_name="Ticker", value_name="Volume")
    fig = px.bar(
        vol_melted,
        x="Date",
        y="Volume",
        color="Ticker",
        barmode="group",
        labels={"Date": "Data"},
        template="plotly_white",
    )
    fig.update_layout(hovermode="x unified", legend_title="Ticker")
    st.plotly_chart(fig, use_container_width=True)

with tab_vola:
    st.subheader("Volatilidade Móvel — Desvio Padrão 21 dias")
    fig = px.line(
        volatility.reset_index(),
        x="Date",
        y=selected,
        labels={"value": "Volatilidade (%)", "Date": "Data", "variable": "Ticker"},
        template="plotly_white",
    )
    fig.update_layout(hovermode="x unified", legend_title="Ticker")
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Janela móvel de 21 dias úteis sobre os retornos diários.")

with tab_pie:
    st.subheader("Participação no Volume Total 2025 (%)")
    total_volumes = volume[selected].sum()
    fig = px.pie(
        names=total_volumes.index,
        values=total_volumes.values,
        template="plotly_white",
        hole=0.35,
    )
    fig.update_traces(textinfo="label+percent")
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Volume financeiro acumulado de cada ativo no período selecionado.")
