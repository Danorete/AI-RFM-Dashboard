# RFM Decision Memo: Customer Purchase Behavior Analysis

**Source file:** `rfm_results.csv` in this folder (5,837 customers), regenerated December 30, 2026 after correcting how cancellations and tied scores are handled. The dashboard reads the same file.

**Dataset:** Online Retail II, cleaned from 1,067,371 rows to 796,870 usable rows (779,002 purchase lines and 17,868 cancellation lines). Recency is measured against one day after the last purchase in the dataset. Frequency is distinct purchase invoices per customer, including any that were later cancelled. Monetary is purchases minus cancellations.

## Bottom line

Revenue is highly concentrated. Champions and Loyal Customers together are 2,449 customers (42.0%) and account for £13,917,806.33 (85.0%) of the £16,382,628.02 total. The top 20% of customers (1,168 customers) drive 76.6% of revenue.

The first group to act on is the 642 customers in Can't Lose Them and At Risk. They previously spent £1,408,066.46 (8.6% of revenue) and have not bought in about a year on average. That is past spend, not a forecast of what a campaign would bring back.

## Who these customers are

Many of this retailer's customers are wholesalers, according to the dataset's publisher (UCI). The data does not mark which ones, so read the segments with that in mind:

- **Loyalty** may mean a shop restocking on schedule, not a shopper who loves the brand.
- **Frequency** may follow the customer's own trade and seasons.
- **Win back** may take an account call about price, stock or service, not a coupon. One lost wholesaler can matter more than many lost shoppers.

Before any campaign, label the largest accounts as trade or retail.

## Segment table (synced file, verified)

| Segment | Customers | Share of customers | Revenue | Share of revenue | Avg spend | Avg days since last purchase | Avg orders |
|---|---:|---:|---:|---:|---:|---:|---:|
| Champions | 1,282 | 22.0% | £11,412,907.67 | 69.7% | £8,902.42 | 19.3 | 17.18 |
| Loyal Customers | 1,167 | 20.0% | £2,504,898.66 | 15.3% | £2,146.44 | 72.4 | 5.99 |
| Can't Lose Them | 219 | 3.8% | £868,462.88 | 5.3% | £3,965.58 | 340.6 | 9.16 |
| At Risk | 423 | 7.2% | £539,603.58 | 3.3% | £1,275.66 | 363.6 | 3.69 |
| Hibernating | 558 | 9.6% | £338,460.84 | 2.1% | £606.56 | 404.8 | 2.12 |
| Lost | 1,132 | 19.4% | £252,841.19 | 1.5% | £223.36 | 474.6 | 1.09 |
| Potential Loyalists | 338 | 5.8% | £194,279.84 | 1.2% | £574.79 | 26.4 | 2.32 |
| Needs Attention | 245 | 4.2% | £156,996.50 | 1.0% | £640.80 | 109.7 | 2.34 |
| About to Sleep | 228 | 3.9% | £56,148.06 | 0.3% | £246.26 | 106.4 | 1.11 |
| New Customers | 245 | 4.2% | £58,028.80 | 0.4% | £236.85 | 28.1 | 1.16 |
| **Total** | **5,837** | **100%** | **£16,382,628.02** | **100%** | **£2,806.69** | — | — |

## Recommendations, in priority order

### 1. Win back Can't Lose Them first (219 customers, £868,462.88 past spend)

These customers bought often (9.16 orders on average) and spent heavily (£3,965.58 on average), but their last purchase was about 341 days ago. They are the highest value lapsed group, so they get personal outreach first, not a generic blast. Ten customers hold 33% of this group's past spend, so start with a call to each of them. Test a winback offer against a holdout group and measure return purchases within 60 days.

### 2. Re-engage At Risk (423 customers, £539,603.58 past spend)

Lower past spend than Can't Lose Them (£1,275.66 on average) and a similar gap since last purchase (about 364 days). Use a reminder plus a modest incentive, and test discount versus no discount so the business learns whether the incentive actually causes the return.

### 3. Protect Champions and Loyal Customers (2,449 customers, 85.0% of revenue)

Do not discount this group by default. They already buy often and recently. Give early access, reliable availability, and good service, and watch repeat purchase rate and churn. Any drop here matters more than gains anywhere else.

### 4. Grow Potential Loyalists (338 customers) and onboard New Customers (245 customers)

Both groups bought recently (about 26 to 28 days ago), but they need different goals.

- **Potential Loyalists: the next order.** 310 of 338 already have two or more orders, so the aim is a regular habit. Suggest products that go with past orders and measure how many order again within 60 days.
- **New Customers: the second order.** 205 of 245 have ordered once. Use a simple onboarding offer and measure the second order rate within 60 days.

### 5. Spend lightly on Hibernating and Lost (1,690 customers combined, about £591,302 past spend)

Their average past spend is low (£606.56 and £223.36) and their last purchases were over a year ago on average. Use low cost reactivation only and keep them out of expensive campaigns unless they respond.

### 6. Light touch for Needs Attention and About to Sleep (473 customers combined)

These customers sit in the middle on recency (about 106 to 110 days). Product recommendations and a reminder are enough. Do not spend winback level effort here yet.

## Test plan (do not roll out to everyone at once)

For each offer above, hold out a control group from the same segment, run for 60 days, and compare return purchase rate as the primary metric and revenue per targeted customer as the secondary metric. Any lift claimed from this memo before a test runs is an assumption, not a result.

**The control group is essential.** At four past dates, 17% to 33% of Can't Lose Them customers bought again within 60 days. The data does not show whether the retailer was running campaigns then. Without a control group, a campaign would take credit for customers who would have returned anyway.

**These groups are small, so only large lifts can be detected.** The table assumes 20% would return anyway, a 95% confidence level and an 80% chance of detecting a real effect.

| Group tested | Customers per half | Smallest lift the test can reliably detect |
|---|---:|---:|
| Can't Lose Them | about 110 | about 17 percentage points (20% to 37%) |
| Can't Lose Them and At Risk together | about 321 | about 10 percentage points (20% to 30%) |

A smaller lift could be real and still not show up. Test the two groups together, or treat a Can't Lose Them result as directional.

## Caveats a reviewer should know

- RFM looks backward. It describes who bought, not why, and it cannot prove an offer will work.
- Segments come from quintile scores, so the thresholds move with the snapshot date. Only 53.6% of customers kept the same label 90 days later. Recompute before any real campaign.
- An [exploratory check](validation/README.md) on past dates found that the segments line up with later buying. It does not show that any offer here would work.
- Monetary here is revenue net of cancellations, not profit. There is no margin, product, or channel data in this table, so do not use it to judge profitability by segment.
- **How cancelled orders count.** A cancellation row lowers spend but is never counted as an order or a purchase date. The original sale it cancels still counts toward Frequency, and toward Recency if it is the customer's latest purchase, because the data does not link the two rows. Customers with no net spend are not scored at all.
- 1,294 cancellation lines (£127,438.43) have no purchase of the same item by the same customer in this data. They still reduce that customer's spend. Most of that amount is manual adjustments and other non-product entries.
- Non-product lines such as postage, discounts and manual adjustments are included in net revenue. Together they add £38,613.41, about 0.2% of the total.
- 243,007 raw rows have no Customer ID and are not in this analysis.
- The source dataset is a UK retailer, so all monetary figures are in pounds sterling (£), including the dashboard's average monetary value.
- The dashboard's AI summary is generated from segment counts only, not customer level data. Treat it as a drafting aid, and let the segment rules decide who lands where.
