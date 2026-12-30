# AI-RFM-Dashboard

**[Live demo](https://ore-rfm-dashboard.streamlit.app/)** | **[Decision memo](RFM_Decision_Memo.md)** | **[Do the segments hold up?](validation/README.md)** | **[Full project story](PROJECT_STORY.md)**

Which customers drive a retailer's revenue, and what should the business do about each group? This project turns 1,067,371 raw retail records into 10 customer segments, using RFM: how recently, how often and how much each customer bought.

## Key findings

- **Revenue is concentrated.** The top 20% of customers (1,168 of 5,837) drive **76.6%** of £16,382,628.02 in net revenue.
- **The first group to act on is small.** 642 lapsed customers (Can't Lose Them and At Risk) once spent £1,408,066.46. That is past spend, not a forecast.
- **The segments line up with later buying.** At four past dates, 69% to 80% of Champions bought again within 90 days, against 6% to 13% of Lost customers. This is an [exploratory check](validation/README.md), not proof that a campaign would work.

![Dashboard chart comparing each segment's share of customers with its share of net revenue. Champions are 22.0% of customers and 69.7% of revenue; Lost customers are 19.4% of customers and 1.5% of revenue.](rfm-dashboard.png)

**How the numbers are checked:** every removed row is counted in a [cleaning audit](cleaning_audit.csv), and automated tests compare the headline figures here with the saved results. In December 2026 I [corrected two errors](#december-2026-correction), one of which had overstated revenue by 6.1%.

## Segments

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

Champions and Loyal Customers together (2,449 customers) account for **85.0%** of revenue. Many of this retailer's customers are wholesalers, which changes what "loyal" means here; see [Caveats](#caveats).

## RFM method

Each customer is measured on:
- **Recency:** days since their last purchase, counted from one day after the dataset's last purchase
- **Frequency:** number of distinct purchase invoices, including any that were later cancelled (see [Caveats](#caveats))
- **Monetary:** purchases minus cancellations

Each measure is scored 1 to 5 by percentile rank, and customers with the same value always get the same score. In this data the cutoffs are:

| Score | Recency (days) | Frequency (orders) | Monetary (net spend) |
|---:|---:|---:|---:|
| 5 | 1 to 19 | 9 to 398 | £2,855.17 to £570,380.61 |
| 4 | 20 to 58 | 5 to 8 | £1,189.38 to £2,850.29 |
| 3 | 59 to 186 | 3 to 4 | £596.67 to £1,188.46 |
| 2 | 187 to 408 | 2 | £276.75 to £596.40 |
| 1 | 409 to 739 | 1 | £1.90 to £276.56 |

Segments compare the Recency score with the average of the Frequency and Monetary scores. That separates a lapsed big spender ("Can't Lose Them") from a brand-new customer with one small purchase ("New Customers"). A customer with only one order can't be a Champion or Loyal Customer. See `customer_analysis_explained.txt` for a full walkthrough.

## Data and cleaning

Source: Chen, D. (2019), [Online Retail II](https://doi.org/10.24432/C5CG6D), UCI Machine Learning Repository, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It holds two years of line items (December 2009 to December 2011) from a UK-based online gift retailer.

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

## Run the dashboard

Works with Python 3.11 and 3.13.

```
pip install -r requirements.txt
streamlit run ai_dashboard.py
```

This reads the saved `rfm_results.csv`, so it needs no raw data. The "Generate Insights with Claude" button also needs an Anthropic API key in a `.env` file. Without one, the rest of the dashboard still works.

```
ANTHROPIC_API_KEY=your_key_here
```

## Rebuild the results

The raw data is too large for this repo. UCI provides it as an Excel file with one sheet per year, so it has to be converted to CSV first.

1. Download and unzip the [UCI file](https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip), then put `online_retail_II.xlsx` in this repo's root folder.
2. Run:

```
pip install -r requirements-dev.txt
python convert_raw_data.py     # Excel to online_retail_II.csv, about a minute
python customer_analysis.py    # rewrites rfm_results.csv and cleaning_audit.csv
python validate_segments.py    # rewrites the tables in validation/
```

## Tests

```
pip install -r requirements-dev.txt
pytest
```

The tests run on GitHub for every pull request. They cover cancellations, ties, duplicates, bad dates, every segment rule, the dashboard without an API key, and whether revenue reconciles from raw rows to customers. They also check the main figures in the documents against the saved results, but not every figure, such as the v1 and v2 comparison. Tests that need the raw data are skipped when it isn't there, including on GitHub.

## Project history

This repo holds **one project in two versions**.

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

### What changed from v1 to v2

v1 added the three RFM scores into one total (3 to 15) and cut it into 5 bands. That hid *which* score was high, so a label could contradict its own name. Applying both rules to the corrected data shows the difference:

- **182 "Loyal Customers" had actually stopped buying.** For example, customer 13093 spent £53,274 net over 55 orders but hadn't bought in 276 days. v2 calls them "Can't Lose Them."
- **419 "At Risk" customers had just bought.** They were new or small buyers who needed onboarding, not a win-back offer.
- **"Lost" covered only the lowest possible score:** 443 customers under v1's rule, versus 1,132 under v2's.

v2 segments on two axes instead, Recency against the average of Frequency and Monetary, which gives 10 segments that each map to one action. **2,946 of 5,837 customers (50.5%) get a different segment name.** The new labels match their definitions more closely, but relabeling is not a measured accuracy gain: no campaign has been run to test either version. In the [exploratory check](validation/README.md), v2 was not clearly better than v1 at ranking who would buy again. Its advantage is that each label points to an action.

## Caveats

- **Many customers are wholesalers.** UCI says so, but the data does not mark which ones. A frequent buyer may be a shop restocking, not a loyal shopper, and winning one back may take an account call, not a coupon.
- RFM looks backward. It describes who bought, not why, and can't prove a marketing offer will work.
- **Labels go stale.** Score cutoffs move with the snapshot date, and only 53.6% of customers kept the same label 90 days later. Recompute the segments before any campaign.
- Monetary here is revenue net of cancellations, not profit. There's no margin, product, or channel data in this table.
- **How cancelled orders count.** A cancellation row lowers spend but is never counted as an order or a purchase date. The original sale it cancels still counts toward Frequency, and toward Recency if it is the customer's latest purchase, because the data does not link the two rows. Customers with no net spend are not scored at all.
- 1,294 cancellation lines (£127,438.43) have no purchase of the same item by the same customer in this data. They still reduce that customer's spend. Most of that amount is manual adjustments and other non-product entries.
- Non-product lines such as postage, discounts and manual adjustments are included in net revenue. Together they add £38,613.41, about 0.2% of the total.
- 243,007 rows have no Customer ID and are outside this analysis.
- The source dataset is from a UK retailer. All money figures are in pounds sterling (£), including the dashboard's average monetary value.
- The dashboard's AI summary is generated from segment counts only, not customer-level data — treat it as a drafting aid, not an analysis of individual customers.
