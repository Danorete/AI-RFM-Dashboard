import os
from pathlib import Path

import altair as alt
import anthropic
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

_DIR = Path(__file__).resolve().parent
load_dotenv(_DIR / ".env")

MODEL = "claude-sonnet-4-6"
MAX_TOKENS = 1000
CURRENCY = "£"  # Online Retail II prices are in pounds sterling
REQUIRED_COLUMNS = {"Customer ID", "Recency", "Frequency", "Monetary", "Segment"}

st.set_page_config(page_title="RFM AI Dashboard", layout="wide")
st.title("Customer Segment AI Insights")
st.markdown("Powered by RFM Analysis + Claude AI")


@st.cache_data
def load_rfm() -> pd.DataFrame:
    return pd.read_csv(_DIR / "rfm_results.csv")


def build_segment_table(data: pd.DataFrame) -> pd.DataFrame:
    """One row per segment: size, revenue, and average behavior."""
    table = (
        data.groupby("Segment")
        .agg(
            Customers=("Customer ID", "count"),
            Revenue=("Monetary", "sum"),
            AvgSpend=("Monetary", "mean"),
            AvgDaysSinceLastPurchase=("Recency", "mean"),
            AvgOrders=("Frequency", "mean"),
        )
        .sort_values("Revenue", ascending=False)
        .reset_index()
    )
    table["RevenueShare"] = table["Revenue"] / table["Revenue"].sum() * 100
    return table


def top_20_share(data: pd.DataFrame) -> float:
    """Share of revenue from the top 20% of customers by spend (same rule as customer_analysis.py)."""
    cutoff = data["Monetary"].quantile(0.80)
    return data.loc[data["Monetary"] >= cutoff, "Monetary"].sum() / data["Monetary"].sum() * 100


def get_api_key() -> str | None:
    key = os.getenv("ANTHROPIC_API_KEY")
    if key:
        return key
    try:
        return st.secrets.get("ANTHROPIC_API_KEY")
    except Exception:
        return None


@st.cache_data(show_spinner=False)
def generate_insights(summary_text: str, model: str) -> str:
    """Call Claude once per distinct summary. Cached, so repeat clicks and repeat
    visitors reuse the answer instead of spending more of the API budget."""
    api_key = get_api_key()
    if not api_key:
        raise RuntimeError("No ANTHROPIC_API_KEY configured")
    client = anthropic.Anthropic(api_key=api_key)
    message = client.messages.create(
        model=model,
        max_tokens=MAX_TOKENS,
        messages=[
            {
                "role": "user",
                "content": f"""You are a senior data analyst. Below is a segment level summary from an RFM analysis of an online retailer's customers. All money is in pounds sterling (£). Use only the numbers provided and do not invent figures.

{summary_text}

For each segment provide:
1. What this segment means for the business
2. Risk level (churn risk, growth potential)
3. Specific marketing recommendations
4. Priority level

Weigh priority by revenue at stake, not just customer count. Keep it concise and actionable.""",
            }
        ],
    )
    return message.content[0].text


df = load_rfm()
missing = REQUIRED_COLUMNS - set(df.columns)
if missing:
    st.error(f"rfm_results.csv is missing columns: {', '.join(sorted(missing))}")
    st.stop()

df["Customer ID"] = df["Customer ID"].astype(int)
segments = build_segment_table(df)
pareto_share = top_20_share(df)

st.subheader("Key Metrics")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Customers", f"{len(df):,}")
c2.metric("Total Revenue", f"{CURRENCY}{df['Monetary'].sum():,.0f}")
c3.metric("Avg Monetary Value", f"{CURRENCY}{df['Monetary'].mean():,.2f}")
c4.metric("Top 20% of Customers Drive", f"{pareto_share:.1f}% of revenue")

st.subheader("Segment Distribution")
left, right = st.columns(2)
with left:
    st.caption("Customers per segment")
    st.altair_chart(
        alt.Chart(segments)
        .mark_bar()
        .encode(
            x=alt.X("Segment:N", sort="-y", axis=alt.Axis(labelAngle=-45)),
            y=alt.Y("Customers:Q"),
            tooltip=["Segment", "Customers"],
        ),
        width="stretch",
    )
with right:
    st.caption("Share of revenue per segment (%)")
    st.altair_chart(
        alt.Chart(segments)
        .mark_bar(color="#e45756")
        .encode(
            x=alt.X("Segment:N", sort="-y", axis=alt.Axis(labelAngle=-45)),
            y=alt.Y("RevenueShare:Q", title="Revenue share (%)"),
            tooltip=[
                "Segment",
                alt.Tooltip("RevenueShare:Q", format=".1f", title="Revenue share (%)"),
                alt.Tooltip("Revenue:Q", format=",.0f", title=f"Revenue ({CURRENCY})"),
            ],
        ),
        width="stretch",
    )

st.subheader("Revenue Concentration")
ranked = df.sort_values("Monetary", ascending=False).reset_index(drop=True)
ranked["CustomerPercentile"] = (ranked.index + 1) / len(ranked) * 100
ranked["CumulativeRevenueShare"] = ranked["Monetary"].cumsum() / ranked["Monetary"].sum() * 100
pareto_line = (
    alt.Chart(ranked)
    .mark_line()
    .encode(
        x=alt.X("CustomerPercentile:Q", title="Top X% of customers by spend"),
        y=alt.Y("CumulativeRevenueShare:Q", title="Cumulative share of revenue (%)"),
    )
)
marker = alt.Chart(pd.DataFrame({"x": [20]})).mark_rule(strokeDash=[4, 4]).encode(x="x:Q")
st.altair_chart(pareto_line + marker, width="stretch")
st.caption(f"The dashed line marks the top 20% of customers, who account for {pareto_share:.1f}% of revenue.")

st.subheader("Segment Summary")
st.dataframe(
    segments.rename(
        columns={
            "AvgSpend": f"Avg spend ({CURRENCY})",
            "Revenue": f"Revenue ({CURRENCY})",
            "RevenueShare": "Revenue share (%)",
            "AvgDaysSinceLastPurchase": "Avg days since last purchase",
            "AvgOrders": "Avg orders",
        }
    ).round(1),
    hide_index=True,
    width="stretch",
)
with st.expander("Sample of customer level data"):
    st.dataframe(df.head(20), hide_index=True)

st.subheader("AI-Generated Insights")
st.caption("Generated from the segment summary above. Results are cached to keep API usage low.")

if st.button("Generate Insights with Claude"):
    summary_text = (
        segments.round(1).to_string(index=False)
        + f"\n\nTop 20% of customers drive {pareto_share:.1f}% of total revenue."
    )
    with st.spinner("Claude is analyzing your customer segments..."):
        try:
            st.markdown(generate_insights(summary_text, MODEL))
        except RuntimeError:
            st.warning("AI insights are not configured for this deployment (no API key set).")
        except anthropic.APIError:
            st.warning(
                "AI insights are unavailable right now. The usage budget for this demo may be used up, "
                "or the service is temporarily down. The charts and tables above are unaffected."
            )
