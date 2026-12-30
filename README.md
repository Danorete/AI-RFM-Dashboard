## AI-RFM-Dashboard

**[Live Demo](https://ore-rfm-dashboard.streamlit.app/)** | **[Full Project Story](PROJECT_STORY.md)** | **[Decision Memo](RFM_Decision_Memo.md)** | Python · Streamlit · Claude API

![Dashboard](rfm-dashboard.png)

An AI-powered customer segmentation dashboard that combines RFM
(Recency, Frequency, Monetary) analysis with Claude AI to generate
automated business insights and marketing recommendations.

## Project Versions

This repo holds **one project in two versions**: Customer Purchase Behavior & RFM Segmentation.

| Version | Folder | What it is |
|---|---|---|
| **v2 (current)** | repo root | Streamlit dashboard with 10 pattern-based segments, Claude AI insights, and a decision memo. Refund and tie handling corrected December 30, 2026 |
| v1 (Mar 2026) | [`v1-original-analysis/`](v1-original-analysis/) | Original Python script: 5 segments based on the total RFM score. Archived as first published, with known errors |

Both versions use the same dataset. v2 changed how customers are put into segments (see [why](v1-original-analysis/README.md#why-v2-replaced-it)) and added the dashboard and AI layer. v1 was first published as a separate repo, `Customer-Purchase-Behavior-Analysis`, which now points here.

### December 2026 correction

Two errors affected every earlier version of these results. Both are fixed, and all current figures below come from the corrected run.

- **Cancelled orders counted as revenue.** The old cleaning deleted cancellation rows but kept the original sales. The two largest cases were customer 16446 (an order of about £168,470, cancelled 12 minutes later) and customer 12346 (about £77,184, cancelled 16 minutes later). Both were scored as top spenders. Their net spend is slightly below zero, so they are no longer scored. Cancellations now reduce the customer's spend, which lowered total revenue from £17.37M to £16.38M.
- **Tied customers could score differently.** Two customers with the same number of orders could get different Frequency scores depending on their order in the file. Identical values now always get identical scores.

The corrected run also adds one **new rule that was not part of the original published method**: a customer with only one order can't be a Champion or Loyal Customer. This is a methodology choice, not an error fix. It changes the label of 3 customers in the corrected data.

The top 20% of customers now hold 76.6% of revenue. Before the fix, this repo reported 77.2%.

### What changed from v1 to v2

v1 added the three RFM scores into one total (3 to 15) and cut it into 5 bands. That hid *which* score was high, so a label could contradict its own name. Applying both rules to the corrected data shows the difference:

- **182 "Loyal Customers" had actually stopped buying.** For example, customer 13093 spent £53,274 net over 55 orders but hadn't bought in 276 days. v2 calls them "Can't Lose Them."
- **419 "At Risk" customers had just bought.** They were new or small buyers who needed onboarding, not a win-back offer.
- **"Lost" covered only the lowest possible score:** 443 customers under v1's rule, versus 1,132 under v2's.

v2 segments on two axes instead, Recency against the average of Frequency and Monetary, which gives 10 segments that each map to one action. **2,946 of 5,837 customers (50.5%) get a different segment name.** The new labels match their definitions more closely, but relabeling is not a measured accuracy gain: no campaign has been run to test either version.

📖 **[Read the full project story](PROJECT_STORY.md)**: the problem, every v1 step, the issues found, the v2 redesign, the customer-by-customer comparison, the decision memo and a full timeline.

## Features
- Pattern-based RFM segmentation into 10 behavioral segments across 5,837 customers
- Cancellations netted against each customer's spend, with a row-by-row cleaning audit
- Interactive segment distribution charts
- AI-generated business insights powered by Claude API
- Actionable marketing recommendations per segment

## Dataset & Cleaning

Source: [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), 1,067,371 transaction line items from a UK-based online retailer.

`customer_analysis.py` cleans the data in this order and saves the result to [`cleaning_audit.csv`](cleaning_audit.csv):

| Step | Rows | Amount |
|---|---:|---:|
| Raw rows | 1,067,371 | £19,287,250.57 |
| No Customer ID | -243,007 | -£2,638,958.18 |
| Exact duplicate rows | -26,479 | -£358,301.10 |
| Unreadable dates | 0 | £0.00 |
| Price not above zero, or no quantity | -70 | £0.00 |
| Customers with no net spend | -945 | +£92,636.75 |
| **Usable rows** | **796,870** | **£16,382,628.04** |

The usable rows are 779,002 purchase lines (£17,053,145.04) and 17,868 cancellation lines (-£670,517.00), across 5,837 customers. The last removal raises the total because those customers had more cancelled than bought in this data.

## RFM Method

Each customer is scored on three dimensions from the cleaned transactions:
- **Recency:** days since their last purchase (reference date = one day after the dataset's last purchase)
- **Frequency:** number of distinct purchase invoices, including any that were later cancelled (see [Caveats](#caveats))
- **Monetary:** purchases minus cancellations

Each metric is scored 1 to 5 by percentile rank, with Recency reversed so a more recent purchase scores higher. Customers with the same value always get the same score. `RFM_Score` is the sum of the three. Segments are assigned from the Recency score (R) together with the average of the Frequency and Monetary scores (FM), not from `RFM_Score` alone. That separates a lapsed big spender ("Can't Lose Them") from a brand-new customer with one small purchase ("New Customers"). A customer with only one order can't be a Champion or Loyal Customer. See `customer_analysis_explained.txt` for a full walkthrough.

## Segments & Key Findings

| Segment | Customers | Revenue Share | Avg Spend |
|---|---:|---:|---:|
| Champions | 1,282 | 69.7% | £8,902.42 |
| Loyal Customers | 1,167 | 15.3% | £2,146.44 |
| Can't Lose Them | 219 | 5.3% | £3,965.58 |
| At Risk | 423 | 3.3% | £1,275.66 |
| Hibernating | 558 | 2.1% | £606.56 |
| Lost | 1,132 | 1.5% | £223.36 |
| Potential Loyalists | 338 | 1.2% | £574.79 |
| Needs Attention | 245 | 1.0% | £640.80 |
| About to Sleep | 228 | 0.3% | £246.26 |
| New Customers | 245 | 0.4% | £236.85 |
| **Total** | **5,837** | **100%** | **£2,806.69** |

Total net revenue across all 5,837 customers: £16,382,628.02.

- The top 20% of customers (1,168 customers) drive **76.6%** of revenue.
- Champions + Loyal Customers (2,449 customers) account for **85.0%** of revenue.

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

## Regenerating rfm_results.csv (optional)

`customer_analysis.py` re-runs the full RFM pipeline from the raw transaction data, but **the raw dataset is not included in this repo** (it's 95MB — too large to commit). It does not run out of the box from a fresh clone.

To regenerate the results yourself:
1. Download `online_retail_II.csv` from the [UCI Online Retail II dataset](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
2. Place it in this repo's root folder (same folder as `customer_analysis.py`)
3. Run:
```
python customer_analysis.py
```
This overwrites `rfm_results.csv` and `cleaning_audit.csv` in place, so only do this if you intend to regenerate the results.

## Tests

```
pip install pytest
pytest
```

The tests cover cancellations, ties, duplicates, bad dates, every segment rule, and whether revenue reconciles from raw rows to customers. They also check that the headline and segment figures in the documents match the saved results. They do not check every figure in every document, such as the v1 and v2 comparison. Two tests need the raw file and are skipped without it: one reruns the full pipeline, the other checks the cancellation and non-product figures under Caveats.

## Links

- **Live demo:** https://ore-rfm-dashboard.streamlit.app/
- **Repo:** https://github.com/Danorete/AI-RFM-Dashboard
- **Decision memo:** [RFM_Decision_Memo.md](RFM_Decision_Memo.md)

## Caveats

- RFM looks backward — it describes who bought, not why, and can't prove a marketing offer will work.
- Quintile thresholds move with the snapshot date; segments should be recomputed before any live campaign.
- Monetary here is revenue net of cancellations, not profit. There's no margin, product, or channel data in this table.
- **How cancelled orders count.** A cancellation row lowers spend but is never counted as an order or a purchase date. The original sale it cancels still counts toward Frequency, and toward Recency if it is the customer's latest purchase, because the data does not link the two rows. Customers with no net spend are not scored at all.
- 1,294 cancellation lines (£127,438.43) have no purchase of the same item by the same customer in this data. They still reduce that customer's spend. Most of that amount is manual adjustments and other non-product entries.
- Non-product lines such as postage, discounts and manual adjustments are included in net revenue. Together they add £38,613.41, about 0.2% of the total.
- 243,007 rows have no Customer ID and are outside this analysis.
- The source dataset is from a UK retailer. All money figures are in pounds sterling (£), including the dashboard's average monetary value.
- The dashboard's AI summary is generated from segment counts only, not customer-level data — treat it as a drafting aid, not an analysis of individual customers.
