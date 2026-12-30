import os
from pathlib import Path

import altair as alt
import anthropic
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

_DIR = Path(__file__).resolve().parent
load_dotenv(_DIR / ".env")

st.set_page_config(page_title="RFM AI Dashboard", layout="wide")
st.title("Customer Segment AI Insights")
st.markdown("Powered by RFM Analysis + Claude AI")

@st.cache_data
def load_rfm():
    return pd.read_csv(_DIR / "rfm_results.csv")

df = load_rfm()

st.subheader("Customers vs Revenue by Segment")
shares = df.groupby("Segment")["Monetary"].agg(["size", "sum"])
shares = (shares / shares.sum()).set_axis(["Share of customers", "Share of net revenue"], axis=1)
order = shares.sort_values("Share of net revenue", ascending=False).index.tolist()
measures = shares.columns.tolist()
bars = alt.Chart(shares.reset_index().melt("Segment", var_name="Measure", value_name="Share")).encode(
    y=alt.Y("Segment:N", sort=order, title=None, axis=alt.Axis(labelLimit=200)),
    yOffset=alt.YOffset("Measure:N", sort=measures),
    x=alt.X("Share:Q", title="Share of total", axis=alt.Axis(format="%", tickCount=5)),
    tooltip=["Segment", "Measure", alt.Tooltip("Share:Q", format=".1%")],
)
st.altair_chart(
    bars.mark_bar(cornerRadiusEnd=4).encode(
        color=alt.Color("Measure:N", sort=measures, legend=alt.Legend(orient="top", title=None),
                        scale=alt.Scale(domain=measures, range=["#257de0", "#f47230"])))
    + bars.mark_text(align="left", dx=4, color="gray").encode(text=alt.Text("Share:Q", format=".1%")),
    width="stretch", height=520,
)

st.subheader("AI-Generated Insights")

api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    st.info("AI insights are turned off because no Anthropic API key is set. The rest of the dashboard works without one.")
elif st.button("Generate Insights with Claude"):
    segment_summary = df["Segment"].value_counts().to_string() if "Segment" in df.columns else df.describe().to_string()
    
    try:
        with st.spinner("Claude is analyzing your customer segments..."):
            message = anthropic.Anthropic(api_key=api_key).messages.create(
                model="claude-sonnet-4-6",
                max_tokens=1000,
                messages=[
                    {
                        "role": "user",
                        "content": f"""You are a senior data analyst. Analyze these customer segments from an RFM analysis and provide actionable business insights:

{segment_summary}

For each segment provide:
1. What this segment means for the business
2. Risk level (churn risk, growth potential)
3. Specific marketing recommendations
4. Priority level

Keep it concise and actionable."""
                    }
                ]
            )
            
            st.markdown(message.content[0].text)
    except anthropic.AnthropicError:
        st.error("Claude could not generate insights right now. Please try again later.")

st.subheader("Key Metrics")
col1, col2, col3 = st.columns(3)
col1.metric("Total Customers", len(df))
if "Segment" in df.columns:
    col2.metric("Total Segments", df["Segment"].nunique())
if "Monetary" in df.columns:
    col3.metric("Avg Monetary Value", f"£{df['Monetary'].mean():,.2f}")
