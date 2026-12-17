import streamlit as st
import pandas as pd
import plotly.express as px
import sys
sys.path.insert(0, "src")
from forecast import load_inputs, run_forecast

st.set_page_config(page_title="13-Week Cash Forecast & Covenant Tracker", layout="wide")
st.title("13-Week Cash Forecast & Covenant Tracker")
st.caption("PE-backed services company, revolver priced at SOFR + 275 bps (SOFR 30-day average 4.00%, FRED, Dec 2026). Simulated company data.")

banks, flows, terms = load_inputs("data/")

with st.sidebar:
    st.header("Stress test")
    haircut = st.slider("Customer collections shortfall", 0, 40, 0, step=5, format="%d%%") / 100
    surprise = st.number_input("One-time payment ($M)", 0.0, 20.0, 0.0, step=1.0)
    week = st.slider("Week of one-time payment", 1, 13, 8)

df = run_forecast(banks, flows, terms, collections_haircut=haircut,
                  extra_outflow_week=week if surprise else None, extra_outflow=surprise * 1e6)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Opening cash (USD)", f"${banks.balance_usd.sum()/1e6:,.1f}M")
c2.metric("Peak revolver draw", f"${df.revolver_drawn.max()/1e6:,.1f}M", f"of ${terms.revolver_limit/1e6:.0f}M limit", delta_color="off")
c3.metric("Lowest liquidity", f"${df.liquidity.min()/1e6:,.1f}M", f"covenant ${terms.min_liquidity/1e6:.0f}M", delta_color="off")
c4.metric("Peak net leverage", f"{df.net_leverage.max():.2f}x", f"covenant {terms.max_net_leverage:.1f}x", delta_color="off")

breaches = df[~df.all_covenants_ok]
if breaches.empty:
    st.success("All covenants pass in every week.")
else:
    st.error(f"Covenant breach projected in week(s) {', '.join(map(str, breaches.week))}.")

st.subheader("Liquidity vs. covenant floor")
fig = px.line(df, x="week", y="liquidity", markers=True, labels={"liquidity": "Cash + undrawn revolver ($)"})
fig.add_hline(y=terms.min_liquidity, line_dash="dash", annotation_text="Minimum liquidity covenant")
st.plotly_chart(fig, width="stretch")

st.subheader("Revolver balance")
fig2 = px.bar(df, x="week", y="revolver_drawn", labels={"revolver_drawn": "Revolver drawn ($)"})
fig2.add_hline(y=terms.revolver_limit, line_dash="dash", annotation_text="Facility limit")
st.plotly_chart(fig2, width="stretch")

st.subheader("Weekly cash flow and covenant tests")
show = df[["week", "receipts", "disbursements", "revolver_interest", "draw", "repay", "ending_cash",
           "revolver_drawn", "liquidity", "net_leverage", "leverage_ok", "liquidity_ok"]]
st.dataframe(show.round(2), hide_index=True)

st.subheader("Opening cash by bank")
st.dataframe(banks, hide_index=True)
