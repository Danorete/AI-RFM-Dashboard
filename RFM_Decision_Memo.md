# RFM Decision Memo: Customer Purchase Behavior Analysis

**Source file:** `rfm_results.csv` in this folder, synced Oct 24, 2026 from the Aug 18, 2026 export (5,878 customers). The dashboard in this folder now reads this synced file. The older Mar 11, 2026 export was moved to Trash as a recoverable backup.

**Dataset:** Online Retail II transactions, cleaned from 1,067,371 rows to 779,425 usable rows. Recency is measured against one day after the last transaction in the dataset. Frequency is distinct invoices per customer. Monetary is total spend per customer.

## Bottom line

Revenue is highly concentrated. Champions and Loyal Customers together are 2,530 customers (43.0%) and account for $14,714,071.39 (84.7%) of the $17,374,804.27 total. The top 20% of customers (1,175 customers) drive 77.2% of revenue, which matches the headline finding in the project writeup.

The most urgent money is not in finding new customers. It is in the 683 customers in Can't Lose Them and At Risk, who previously spent $1,663,858.01 (9.6% of revenue) and have not bought in about a year on average.

## Segment table (synced file, verified)

| Segment | Customers | Share of customers | Revenue | Share of revenue | Avg spend | Avg days since last purchase | Avg orders |
|---|---:|---:|---:|---:|---:|---:|---:|
| Champions | 1,324 | 22.5% | $11,976,540.97 | 68.9% | $9,045.73 | 20.0 | 16.86 |
| Loyal Customers | 1,206 | 20.5% | $2,737,530.43 | 15.8% | $2,269.93 | 73.9 | 5.77 |
| Can't Lose Them | 241 | 4.1% | $1,094,856.44 | 6.3% | $4,542.97 | 346.1 | 8.61 |
| At Risk | 442 | 7.5% | $569,001.57 | 3.3% | $1,287.33 | 374.8 | 3.56 |
| Hibernating | 638 | 10.9% | $361,902.99 | 2.1% | $567.25 | 417.8 | 1.91 |
| Lost | 1,026 | 17.5% | $218,050.01 | 1.3% | $212.52 | 475.7 | 1.08 |
| Potential Loyalists | 341 | 5.8% | $183,609.38 | 1.1% | $538.44 | 27.3 | 2.19 |
| Needs Attention | 230 | 3.9% | $133,546.03 | 0.8% | $580.63 | 112.1 | 2.10 |
| About to Sleep | 211 | 3.6% | $50,411.84 | 0.3% | $238.92 | 108.1 | 1.09 |
| New Customers | 219 | 3.7% | $49,354.61 | 0.3% | $225.36 | 28.5 | 1.13 |
| **Total** | **5,878** | **100%** | **$17,374,804.27** | **100%** | **$2,955.90** | — | — |

## Recommendations, in priority order

### 1. Win back Can't Lose Them first (241 customers, $1,094,856.44 past spend)

These customers bought often (8.61 orders on average) and spent heavily ($4,542.97 on average), but their last purchase was about 346 days ago. They are the highest value lapsed group, so they get personal outreach and the strongest offer first, not a generic blast. Test a winback offer against a holdout group and measure return purchases within 60 days.

### 2. Re-engage At Risk (442 customers, $569,001.57 past spend)

Lower past spend than Can't Lose Them ($1,287.33 on average) and a similar gap since last purchase (about 375 days). Use a reminder plus a modest incentive, and test discount versus no discount so the business learns whether the incentive actually causes the return.

### 3. Protect Champions and Loyal Customers (2,530 customers, 84.7% of revenue)

Do not discount this group by default. They already buy often and recently. Give early access, reliable availability, and good service, and watch repeat purchase rate and churn. Any drop here matters more than gains anywhere else.

### 4. Grow Potential Loyalists (341 customers) and onboard New Customers (219 customers)

Both groups bought recently (about 27 to 29 days ago) but have only about 1 to 2 orders each. The goal is a second purchase: complementary product suggestions for Potential Loyalists and a simple onboarding offer for New Customers. Measure second order rate within 60 days.

### 5. Spend lightly on Hibernating and Lost (1,664 customers combined, about $579,953 past spend)

Their average past spend is low ($567.25 and $212.52) and their last purchases were over a year ago on average. Use low cost reactivation only and keep them out of expensive campaigns unless they respond.

### 6. Light touch for Needs Attention and About to Sleep (441 customers combined)

These customers sit in the middle on recency (about 108 to 112 days). Product recommendations and a reminder are enough. Do not spend winback level effort here yet.

## Test plan (do not roll out to everyone at once)

For each offer above, hold out a control group from the same segment, run for 60 days, and compare return purchase rate as the primary metric and revenue per targeted customer as the secondary metric. Any lift claimed from this memo before a test runs is an assumption, not a result.

## Caveats a reviewer should know

- RFM looks backward. It describes who bought, not why, and it cannot prove an offer will work.
- Segments come from quintile scores, so the thresholds move with the snapshot date. Recompute before any real campaign.
- Monetary here is revenue, not profit. There is no margin, product, or channel data in this table, so do not use it to judge profitability by segment.
- The source dataset is a UK retailer, so confirm currency before labeling monetary figures as dollars outside this project. The dashboard currently formats average monetary value with a dollar sign.
- The dashboard's AI summary is generated from segment counts only, not customer level data. Treat it as a drafting aid, and let the segment rules decide who lands where.

## Open items for the case study (not done by this memo)

- Update `customer_analysis_explained.txt` from the old 5 segment score bands to the current 10 segment logic.
- Switch `customer_analysis.py` from hardcoded Windows paths to relative paths so it runs on the Mac.
- In the portfolio, merge the two RFM entries into one case study and correct the claims about Snowflake, Power BI, Databricks Genie, automated refresh, and a conversational query interface, unless those pieces are actually built.
- Add a README to the project folder pointing to this memo, the dashboard, and the synced results file.
