# Do the segments hold up?

Exploratory checks on the RFM segments, run on December 30, 2026. `validate_segments.py` produces every table here and saves the full numbers as CSV files in this folder.

**In short**
- The segments line up with later buying.
- v2's 10 segments are **not clearly more predictive** than v1's 5 bands. The case for v2 is clearer actions, not better prediction.
- Labels go stale: about half of customers kept the same label 90 days later.
- Other cleaning choices barely change the results.

These checks look at the past. They do not show that any campaign would work.

## Who bought again?

I scored customers four times, using only the data before December 1, 2010 and March 1, June 1 and September 1, 2011. Then I checked who bought in the following days. Each range covers the four dates.

| Segment | Bought within 60 days | Bought within 90 days |
|---|---:|---:|
| Champions | 59% to 67% | 69% to 80% |
| Loyal Customers | 30% to 39% | 39% to 50% |
| Potential Loyalists | 21% to 35% | 27% to 47% |
| Can't Lose Them | 17% to 33% | 21% to 42% |
| New Customers | 16% to 33% | 20% to 45% |
| At Risk | 16% to 20% | 19% to 29% |
| Needs Attention | 12% to 22% | 18% to 32% |
| Hibernating | 10% to 15% | 15% to 25% |
| About to Sleep | 10% to 14% | 13% to 21% |
| Lost | 4% to 9% | 6% to 13% |

Up to a third of Can't Lose Them customers came back within 60 days. The data doesn't show whether the retailer was contacting them. Either way, a win-back campaign needs a control group.

## Is v2 better than v1 at this?

The ranking score is the chance that a customer who bought within 90 days was ranked above one who didn't. 0.5 is a coin flip and 1.0 is perfect. Each version is ranked using its groups' return rates at the previous date, so neither one sees the answer first.

| Scored on | v1 (5 bands) | v2 (10 segments) |
|---|---:|---:|
| 2011-03-01 | 0.768 | 0.761 |
| 2011-06-01 | 0.792 | 0.795 |
| 2011-09-01 | 0.769 | 0.773 |

The two are within 0.01 of each other each time, and neither wins every time. Both use the same corrected scores.

## How long does a label last?

I scored customers 90 days before the end of the data and again at the end.

| Starting segment | Customers | Same label 90 days later |
|---|---:|---:|
| Lost | 1,017 | 86.4% |
| Champions | 1,257 | 70.1% |
| Hibernating | 501 | 68.5% |
| At Risk | 341 | 60.1% |
| Can't Lose Them | 240 | 44.2% |
| Loyal Customers | 897 | 39.6% |
| Potential Loyalists | 268 | 6.3% |
| New Customers | 235 | 4.7% |
| Needs Attention | 226 | 3.5% |
| About to Sleep | 262 | 1.9% |
| **All customers** | 5,244 | 53.6% |

Some change is expected, since new customers are supposed to move on. But fewer than half of Can't Lose Them kept their label, so an old win-back list would be badly out of date.

## Do the cleaning choices matter?

| Choice | Customers | Net revenue | Top 20% share | Labels changed |
|---|---:|---:|---:|---:|
| Published method | 5,837 | £16,382,628.02 | 76.6% | 0 |
| Leave out postage, discounts and adjustments | 5,832 | £16,361,570.13 | 76.7% | 63 |
| Keep exact duplicate rows | 5,837 | £16,742,430.60 | 76.6% | 66 |
| Leave out unmatched cancellations | 5,846 | £16,519,129.56 | 76.7% | 17 |
| Remove sales that were fully reversed | 5,836 | £16,365,756.78 | 76.6% | 21 |

No choice moves the top 20% share by more than 0.1 percentage points or changes more than 1.2% of labels.

- **Unmatched cancellations** are cancellations of items the customer never bought in this data.
- **Fully reversed sales** are matched on customer, item and quantity. The data doesn't link a cancellation to its sale, so this is an estimate.

## Limits

- One retailer and four dates, so the ranges are rough.
- A purchase that was later cancelled still counts as buying again.
- The windows after September 1 run into the holiday season, when more customers buy.
- Customers with no ID are not included.
