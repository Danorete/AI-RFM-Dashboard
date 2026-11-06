## AI-RFM-Dashboard

**[Live Demo](https://ore-rfm-dashboard.streamlit.app/)** | **[Decision Memo](RFM_Decision_Memo.md)** | Python · Streamlit · Claude API

![Dashboard](rfm-dashboard.png)

An AI-powered customer segmentation dashboard that combines RFM
(Recency, Frequency, Monetary) analysis with Claude AI to generate
automated business insights and marketing recommendations.

## Features
- Pattern-based RFM segmentation into 10 behavioral segments across 5,878 customers
- Customer count and revenue share charts per segment, plus a revenue concentration (Pareto) curve
- Segment summary table with average spend, recency and orders
- AI-generated business insights from Claude, based on the segment summary and cached to keep API usage low
- Actionable marketing recommendations per segment

## Dataset & Cleaning

Source: [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), 1,067,371 transactions from a UK-based online retailer. Prices are in pounds sterling, so every monetary figure in this project is in £.

Cleaning steps (`customer_analysis.py`):
1. Drop rows with no `Customer ID`
2. Drop duplicate rows
3. Remove cancelled invoices (Invoice numbers starting with `C`)
4. Keep only `Quantity > 0` and `Price > 0`
5. Add `TotalPrice = Quantity * Price`

This leaves 779,425 usable rows across 5,878 unique customers.

## RFM Method

Each customer is scored on three dimensions from the cleaned transactions:
- **Recency** — days since their last purchase (reference date = one day after the dataset's last transaction)
- **Frequency** — number of distinct invoices
- **Monetary** — sum of `TotalPrice`

Each metric is split into quintiles (`pd.qcut`, scored 1–5), with Recency reversed so a more recent purchase scores higher. `RFM_Score` is the sum of the three. Segments are assigned from the Recency score (R) together with the average of the Frequency and Monetary scores (FM) — not from `RFM_Score` alone — which is what separates a lapsed big spender ("Can't Lose Them") from a brand-new customer with one small purchase ("New Customers"). See `customer_analysis_explained.txt` for a full walkthrough.

## Segments & Key Findings

| Segment | Customers | Revenue Share | Avg Spend |
|---|---:|---:|---:|
| Champions | 1,324 | 68.9% | £9,045.73 |
| Loyal Customers | 1,206 | 15.8% | £2,269.93 |
| Can't Lose Them | 241 | 6.3% | £4,542.97 |
| At Risk | 442 | 3.3% | £1,287.33 |
| Hibernating | 638 | 2.1% | £567.25 |
| Lost | 1,026 | 1.3% | £212.52 |
| Potential Loyalists | 341 | 1.1% | £538.44 |
| Needs Attention | 230 | 0.8% | £580.63 |
| About to Sleep | 211 | 0.3% | £238.92 |
| New Customers | 219 | 0.3% | £225.36 |
| **Total** | **5,878** | **100%** | **£2,955.90** |

Total revenue across all 5,878 customers: £17,374,804.27.

- The top 20% of customers (1,175 customers) drive **77.2%** of revenue.
- Champions + Loyal Customers (2,530 customers) account for **84.7%** of revenue.

See [RFM_Decision_Memo.md](RFM_Decision_Memo.md) for segment-by-segment recommendations and a test plan.

## Tech Stack
Python, Pandas, Streamlit, Anthropic Claude API

## Setup
1. Clone the repo
2. Create a `.env` file with your Anthropic API key:
```
ANTHROPIC_API_KEY=your_key_here
```
3. Install dependencies:
```
pip install -r requirements.txt
```
4. Run the dashboard:
```
streamlit run ai_dashboard.py
```
This reads the pre-computed `rfm_results.csv` already in this repo, so it runs as-is from a fresh clone.

### Re-running the analysis (optional)
Download the Online Retail II CSV from the UCI link above, save it as `online_retail_II.csv` in the project folder (it is git-ignored), then run:
```
python customer_analysis.py
```
This regenerates `rfm_results.csv`.

### Deploying
On Streamlit Community Cloud, add `ANTHROPIC_API_KEY` under the app's Secrets instead of using a `.env` file. Set a spend limit on the key. If the key is missing or the budget runs out, the app shows a short message and the rest of the dashboard keeps working.

## Regenerating rfm_results.csv (optional)

`customer_analysis.py` re-runs the full RFM pipeline from the raw transaction data, but **the raw dataset is not included in this repo** (it's 95MB — too large to commit). It does not run out of the box from a fresh clone.

To regenerate the results yourself:
1. Download `online_retail_II.csv` from the [UCI Online Retail II dataset](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
2. Place it in this repo's root folder (same folder as `customer_analysis.py`)
3. Run:
```
python customer_analysis.py
```
This overwrites `rfm_results.csv` in place, so only do this if you intend to regenerate the results.

## Links

- **Live demo:** https://ore-rfm-dashboard.streamlit.app/
- **Repo:** https://github.com/Danorete/AI-RFM-Dashboard
- **Decision memo:** [RFM_Decision_Memo.md](RFM_Decision_Memo.md)

## Caveats

- RFM looks backward — it describes who bought, not why, and can't prove a marketing offer will work.
- Quintile thresholds move with the snapshot date; segments should be recomputed before any live campaign.
- Monetary here is revenue, not profit — there's no margin, product, or channel data in this table.
- The source dataset is from a UK retailer, so all monetary figures are in pounds sterling (£).
- The dashboard's AI summary is generated from segment level aggregates (customers, revenue share, average recency, orders and spend), not customer-level data — treat it as a drafting aid, not an analysis of individual customers.
