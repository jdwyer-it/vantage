"""
Vantage - Step 3: the dashboard.

Run with:  streamlit run app.py
"""
import json

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Vantage | Customer Retention", page_icon="🏦", layout="wide")


@st.cache_data
def load():
    df = pd.read_csv("data/scored_customers.csv")
    with open("data/metrics.json") as f:
        metrics = json.load(f)
    return df, metrics


df, metrics = load()

st.title("🏦 Vantage")
st.caption("Spot young bank customers who are drifting away, see the money at risk, and know how to keep them.")

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
risk = st.sidebar.multiselect("Risk level", ["High", "Medium", "Low"], default=["High", "Medium"])
students_only = st.sidebar.checkbox("Students only")
min_age, max_age = st.sidebar.slider("Age", 18, 26, (18, 26))

view = df[df.risk_level.isin(risk) & df.age.between(min_age, max_age)]
if students_only:
    view = view[view.is_student == 1]

# ---------- Headline numbers ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Customers shown", f"{len(view):,}")
c2.metric("High-risk customers", f"{(view.risk_level == 'High').sum():,}")
c3.metric("Yearly money at risk", f"${view.money_at_risk.sum():,.0f}")
c4.metric("Churn caught by calling top 20%", f"{metrics['top20_catch_rate']:.0%}")

tab1, tab2, tab3 = st.tabs(["Who to call first", "Customer deep dive", "Why customers leave"])

# ---------- Tab 1: priority list ----------
with tab1:
    st.subheader("Priority call list (sorted by money at risk)")
    cols = ["customer_id", "name", "age", "risk_level", "churn_probability",
            "money_at_risk", "top_reasons", "suggested_offer"]
    table = view.sort_values("money_at_risk", ascending=False)[cols]
    st.dataframe(
        table,
        use_container_width=True,
        hide_index=True,
        column_config={
            "churn_probability": st.column_config.ProgressColumn("Chance of leaving", format="%.0f%%", min_value=0, max_value=1),
            "money_at_risk": st.column_config.NumberColumn("Money at risk", format="$%.2f"),
        },
    )
    st.download_button("Download call list (CSV)", table.to_csv(index=False), "vantage_call_list.csv")

# ---------- Tab 2: one customer ----------
with tab2:
    if view.empty:
        st.info("No customers match these filters.")
    else:
        options = view.sort_values("money_at_risk", ascending=False)
        pick = st.selectbox("Pick a customer", options.customer_id + " - " + options.name)
        c = view[view.customer_id == pick.split(" - ")[0]].iloc[0]

        a, b, d = st.columns(3)
        a.metric("Chance of leaving", f"{c.churn_probability:.0%}")
        b.metric("Money at risk / year", f"${c.money_at_risk:,.2f}")
        d.metric("Risk level", c.risk_level)

        st.markdown("#### Why Vantage flagged them")
        for r in str(c.top_reasons).split(" | "):
            st.markdown(f"- {r}")
        st.success(f"**Suggested offer:** {c.suggested_offer}")

        st.markdown("#### Their account at a glance")
        st.table(pd.DataFrame({
            "Signal": ["Balance change (3 months)", "Days since last transaction", "Transactions per month",
                       "Money sent to other apps", "Overdraft fees (90 days)", "App logins (30 days)",
                       "Paycheck deposited here", "Months with bank"],
            "Value": [f"{c.balance_trend_pct:+.0f}%", int(c.days_since_last_txn), int(c.monthly_txn_count),
                      f"{c.pct_outflow_to_apps:.0f}%", int(c.overdraft_fees_90d), int(c.app_logins_30d),
                      "Yes" if c.paycheck_direct_deposit else "No", int(c.months_with_bank)],
        }).set_index("Signal"))

# ---------- Tab 3: big picture ----------
with tab3:
    st.subheader("Most common reasons customers are drifting")
    reasons = (view.top_reasons.str.split(" | ", regex=False).explode()
               .loc[lambda s: s != "No strong warning signs"].value_counts())
    st.bar_chart(reasons)

    st.subheader("Money at risk by age")
    st.bar_chart(view.groupby("age").money_at_risk.sum())

    st.subheader("How good is the model?")
    m1, m2, m3 = st.columns(3)
    m1.metric("ROC-AUC", metrics["roc_auc"])
    m2.metric("Precision", f"{metrics['precision']:.0%}")
    m3.metric("Recall", f"{metrics['recall']:.0%}")
    st.caption(f"Tested on {metrics['test_customers']:,} customers the model never saw. Data is synthetic.")
