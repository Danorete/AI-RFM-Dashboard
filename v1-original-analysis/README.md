# v1: Original RFM Analysis (Python script)

This is the **first version** of the Customer Purchase Behavior & RFM Segmentation project. It was built in March 2026 and first published as a separate repo, `Customer-Purchase-Behavior-Analysis`. The current version, **v2**, is the AI dashboard at the [root of this repo](../README.md).

## What v1 did

- Cleaned the [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) dataset: 1,067,371 transactions → 779,425 usable rows across 5,878 customers.
  - Dropped rows with no Customer ID
  - Removed duplicates and cancelled invoices (those starting with "C")
  - Kept only rows with positive quantity and price
  - Added `TotalPrice = Quantity × Price`
- Built a customer-level RFM table and scored each metric 1–5 with quintiles.
- Grouped customers into **5 segments by total RFM score** (3–15):

| Segment | Score range | Customers | Revenue share |
|---|---|---:|---:|
| Champions | 13–15 | 1,295 | 72.1% |
| Loyal Customers | 10–12 | 1,357 | 17.7% |
| At Risk | 7–9 | 1,453 | 7.1% |
| Needs Attention | 4–6 | 1,456 | 2.8% |
| Lost | 3 | 317 | 0.3% |

**Key finding:** The top 20% of customers by spend (1,176 customers) drive **77.2%** of revenue.

## Why v2 replaced it

Adding up R, F and M into one score hides *which* score is high. For example, customer 12346 spent £77,556 but hadn't bought anything in 326 days. Their total score of 12 put them in "Loyal Customers" in v1. In v2 the segments come from the pattern of Recency against Frequency and Monetary, so this customer correctly shows up as **"Can't Lose Them"**: a big spender who has stopped buying. v2 also adds a Streamlit dashboard, AI-generated insights from Claude, and a decision memo.

## Files

- `customer_analysis.py`: the v1 pipeline. File paths are now relative to this folder (they were hardcoded to a local Windows path); the logic is unchanged.
- `rfm_results.csv`: v1 output with the 5-segment labels.

To re-run it, download `online_retail_II.csv` into this folder and run `python customer_analysis.py`.
