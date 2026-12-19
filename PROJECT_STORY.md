# Customer Purchase Behavior & RFM Segmentation: The Full Project Story (v1 to v2)

By Ore Ajibade · Last updated December 19, 2026 · [Back to README](README.md)

## Project at a glance

I turned 1,067,371 raw retail records into a customer segmentation that tells a business who to protect, who to win back and who to spend little on. The project has two versions, built between January and December 2026.

- **v1 (March 2026):** a Python and pandas script that cleaned the UCI Online Retail II dataset, scored every customer on Recency, Frequency and Monetary value (RFM), and sorted them into 5 segments by their total score.
- **v2 (August to October 2026):** the same cleaned data and the same scores, but a new rule set that reads the *pattern* of the scores and produces 10 behavioral segments. v2 adds a live Streamlit dashboard, AI-written segment insights from the Anthropic Claude API, and a decision memo with a test plan.

Both versions now live in one repo, [Danorete/AI-RFM-Dashboard](https://github.com/Danorete/AI-RFM-Dashboard). The live app is at [ore-rfm-dashboard.streamlit.app](https://ore-rfm-dashboard.streamlit.app/).

| Measure | Value |
| --- | --- |
| Raw retail records (invoice line items) | 1,067,371 |
| Records after cleaning | 779,425 |
| Unique customers | 5,878 |
| Total revenue in the cleaned data | £17,374,804.27 |
| Share of revenue from the top 20% of customers (1,176 people) | 77.2% |
| Share of revenue from Champions + Loyal Customers in v2 (2,530 people) | 84.7% |
| Customers whose segment label changed from v1 to v2 | 3,033 (51.6%) |
| Tools | Python, pandas, Altair, Streamlit, Anthropic Claude API, Git and GitHub |

The dataset comes from a UK retailer, so money is in pounds (£). Some earlier write-ups used a dollar sign; this document uses £ throughout.

## Where it started: the problem and the data

The business question was simple: **which customers drive the revenue, and what should the business do about each group?** Most retailers treat every customer the same. A small group usually brings in most of the money, and losing a few of them hurts far more than losing many casual buyers. I wanted to measure that and turn it into a plan.

### The dataset

I used the [UCI Online Retail II dataset](https://archive.ics.uci.edu/dataset/502/online+retail+ii), which I downloaded from [Kaggle](https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci). It holds the transactions of a UK-based online gift retailer.

| Fact | Value |
| --- | --- |
| Rows | 1,067,371 (each row is one product line on an invoice, not a whole order) |
| Columns | 8: Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer ID, Country |
| File size | About 95 MB as a CSV, too big to commit to GitHub |
| Encoding | Latin-1, needed because some product descriptions have special characters |
| Currency | Pounds sterling (£) |

### My starting point and mindset

I was a junior in Computer Information Systems (Data Analytics concentration) at Georgia State University, building a portfolio project that proves real analytics skill. I started in PyCharm with Python and pandas; the project folder sat inside my CIS 3260 coursework folder.

**Why I built it:** for my career goals as an analyst. I wanted hands-on experience with KPIs and customer segmentation, and an RFM project teaches both directly. It wasn't tied to my job as a Retail Sales Associate at World of Coca-Cola, but that job did get me paying close attention to numbers and metrics, like weekly upsell rates and what visitors were shopping for. Looking back, it probably shaped my interest more than I realized at the time.

Three ideas shaped how I worked:

1. **Understand the data before touching it.** I explored columns, data types and missing values first, then decided what to clean.
2. **Every cleaning step needs a reason.** A row without a Customer ID can’t be tied to a person, so it can’t count toward a customer’s value. A cancelled order isn’t a purchase. A negative price is an error.
3. **Explain it so anyone can follow.** I wrote a plain-language walkthrough of every line of code (`customer_analysis_explained.txt`). It starts by explaining what a DataFrame is, so a non-technical reader or an interviewer can follow my logic.

I chose RFM because businesses use it every day for marketing, retention and inventory decisions. It needs only purchase history, and its output is something a marketing team can act on directly.

## v1: how I built the analysis, step by step

v1 is one Python script, `customer_analysis.py` (131 lines), that runs the whole pipeline in seven steps. It reads the raw CSV and writes a one-row-per-customer results file.

### Step 1: Load the data

`pd.read_csv(file_path, encoding="latin-1")` loaded all 1,067,371 rows. Without `latin-1`, Python throws an error on the special characters in product descriptions. In v1 the file path was hardcoded to my laptop (`C:\Users\...\Data Analytics Project\online_retail_II.csv`), so the script only ran on my machine. I fixed this later (see Cleanup and consolidation).

### Step 2: Explore the data (EDA)

I printed the column names, the data types and the count of missing values in each column. Two findings set the cleaning plan:

- 243,007 rows had no Customer ID.
- 4,382 rows had no Description.

The missing descriptions didn’t matter for RFM, because RFM needs only who bought, when and for how much. The missing Customer IDs mattered a lot.

### Step 3: Clean the data

I applied five rules, in this order:

1. **Drop rows with no Customer ID** (`dropna(subset=["Customer ID"])`). A purchase that can’t be tied to a person can’t count toward anyone’s value. This removed 243,007 rows.
2. **Drop exact duplicate rows** (`drop_duplicates()`). Double-recorded lines would inflate frequency and spend.
3. **Remove cancelled orders.** In this dataset an invoice number starting with “C” is a cancellation, so I kept only invoices that do not start with “C”.
4. **Keep only Quantity > 0 and Price > 0.** Zero or negative values are returns, adjustments or errors, not purchases.
5. **Add a TotalPrice column** = Quantity × Price, the revenue of each line.

I also converted InvoiceDate to a real datetime so I could do date math. The result: **779,425 clean rows**, after removing 287,946 (27% of the raw data), across **5,878 unique customers**.

### Step 4: Build the RFM table

I grouped the clean rows by Customer ID and computed three numbers per customer:

- **Recency:** days between the customer’s last purchase and a reference date. I set the reference date to one day after the last transaction in the dataset, so the most recent buyer scores 1 day, not 0.
- **Frequency:** the number of *distinct invoices*, meaning separate shopping trips, not product lines. This avoids counting one 20-item order as 20 purchases.
- **Monetary:** the sum of TotalPrice, the customer’s total spend.

This collapsed 779,425 rows into 5,878 rows, one per customer. The spread was wide:

| Metric | Lowest | Median | Highest |
| --- | --- | --- | --- |
| Recency (days) | 1 | 96 | 739 |
| Frequency (orders) | 1 | 3 | 398 |
| Monetary (£) | 2.95 | 867.74 | 580,987.04 |

1,623 customers (27.6%) bought only once.

### Step 5: Score each customer 1 to 5

I used `pd.qcut` to split customers into five equal-sized groups (quintiles) on each metric:

- **Recency** labels run backwards (5, 4, 3, 2, 1), because fewer days since the last purchase is better.
- **Frequency and Monetary** run forwards (1 to 5). I ranked them first with `.rank(method="first")`. Many customers share the same frequency (for example, all 1,623 one-time buyers), and raw ties would make the quintile edges collide. Ranking breaks the ties so each quintile holds about 1,175 customers.

The scores came out evenly: about 1,167 to 1,188 customers in each Recency bucket and 1,175 to 1,176 in each Frequency bucket.

### Step 6: Segment customers (the v1 rule)

I added the three scores into one `RFM_Score` from 3 to 15, then cut that total into five bands:

| Total RFM score | v1 segment | Intended meaning |
| --- | --- | --- |
| 13 to 15 | Champions | Best customers |
| 10 to 12 | Loyal Customers | Buy regularly, spend well |
| 7 to 9 | At Risk | Used to be good, slowing down |
| 4 to 6 | Needs Attention | Low engagement |
| 3 | Lost | Haven’t bought in a very long time |

### Step 7: The key insight, then export

I found the spending level that separates the top 20% of customers (£2,910.08 and up) and added up their revenue. **The top 20% of customers drive 77.2% of total revenue**, a sharper version of the classic 80/20 rule. Finally, I exported the full RFM table to `rfm_results.csv` for stakeholders, for Tableau, or for SQL.

## v1 results and first release (March 11, 2026)

v1 sorted all 5,878 customers into five segments and confirmed that revenue is heavily concentrated at the top.

| v1 segment | Customers | Share of customers | Revenue (£) | Share of revenue | Average spend (£) | Average days since last purchase |
| --- | --- | --- | --- | --- | --- | --- |
| Champions | 1,295 | 22.0% | 12,533,230 | 72.1% | 9,678.17 | 25.8 |
| Loyal Customers | 1,357 | 23.1% | 3,070,957 | 17.7% | 2,263.05 | 95.7 |
| At Risk | 1,453 | 24.7% | 1,238,840 | 7.1% | 852.61 | 201.7 |
| Needs Attention | 1,456 | 24.8% | 486,127 | 2.8% | 333.88 | 374.4 |
| Lost | 317 | 5.4% | 45,650 | 0.3% | 144.01 | 573.5 |
| **Total** | **5,878** | **100%** | **17,374,804** | **100%** | **2,955.90** |  |

On March 11, 2026 I published the work as its own GitHub repo, `Customer-Purchase-Behavior-Analysis`, in three commits over 21 minutes:

1. 4:51 PM: Initial commit.
2. 4:53 PM: Added `customer_analysis.py` and `rfm_results.csv` (5,878 customer rows).
3. 5:12 PM: Wrote the README: overview, key finding, tools, dataset, a three-part process (cleaning, RFM analysis, segmentation), results and recommendations.

The README’s recommendations were:

- Run targeted retention campaigns for the 1,453 At Risk customers.
- Treat the 317 Lost customers as candidates for re-engagement.
- Use `rfm_results.csv` for stakeholders and for a Tableau visualization.

It listed the tools as Python (pandas), SQL for data extraction and querying, and Excel for supplementary analysis. The repo itself contains only the Python script and the CSV.

## Adding AI: the Streamlit and Claude dashboard

Eleven days after v1, I moved from “a script that prints results” to “an app a business user can open.” On March 22, 2026 I created a second repo, `AI-RFM-Dashboard`, and built a Streamlit dashboard that reads the RFM results and asks Claude to turn them into recommendations.

### What I uploaded on March 22

- `ai_dashboard.py` (67 lines): the app.
- `customer_analysis.py`: the same RFM pipeline, run from a new subfolder, `AI Dashboard for Customer Analysis`.
- `customer_analysis_explained.txt` (237 lines): my plain-language walkthrough of every step.
- `.gitignore` containing `.env`, so my Anthropic API key was never committed.
- A README (written 7 minutes later) with features, tech stack and setup steps. A formatting fix followed the same minute.

### How the app works

I separated the work into two layers on purpose:

1. **The analysis layer** (`customer_analysis.py`) does the heavy cleaning and scoring once and writes `rfm_results.csv`.
2. **The app layer** (`ai_dashboard.py`) only reads that CSV. It never reprocesses 1 million rows, so it loads fast and the scoring logic stays testable on its own.

The app has four parts:

1. **RFM Segment Overview:** the first 20 customer rows, cached with `@st.cache_data` so the file loads once.
2. **Segment Distribution:** a bar chart of customers per segment.
3. **AI-Generated Insights:** a “Generate Insights with Claude” button. It sends the segment counts to the Claude API with a prompt that casts Claude as a senior data analyst. For each segment, the prompt asks what it means for the business, its risk level (churn risk or growth potential), specific marketing recommendations and a priority level, kept concise and actionable. The answer is capped at 1,000 tokens and shown as formatted text.
4. **Key Metrics:** total customers, number of segments and average monetary value.

**A design choice I kept deliberately:** Claude sees only segment counts, never customer-level rows. That protects customer data and keeps the API call small and cheap. It also means the AI text is a drafting aid, not an analysis of individuals; the segment rules decide who lands where.

The API key loads from a `.env` file with `python-dotenv`, and the file path is built from the script’s own folder (`Path(__file__)`). That makes the app portable and the secret stays out of the code.

### Deploying it (August 17, 2026)

The repo sat for five months. Then, on August 17, I made it production-ready and launched it in one evening. Each step is a separate commit:

| Time (ET) | What I did |
| --- | --- |
| 7:15 PM | Added `requirements.txt` (streamlit, pandas, anthropic, python-dotenv) so Streamlit Community Cloud could install dependencies |
| 7:21 PM | Uploaded `rfm_results.csv`, because the cloud app has no copy of the 95 MB raw file and has to read precomputed results |
| 7:37 PM | Replaced the basic `st.bar_chart` with an Altair chart: bars sorted largest to smallest, horizontal labels, hover tooltips |
| 8:31 PM | Added the live demo link and a screenshot to the README |
| 8:36 PM | Uploaded the dashboard screenshot |
| 8:42 PM | Corrected the README’s dataset size from “500K+ transactions” to 1,067,371 |
| 8:45 PM | Rewrote the segmentation logic (the start of v2, covered below) |
| 9:04 PM | Uploaded the regenerated `rfm_results.csv` with the new segments |
| 9:05 PM | Updated the data file path in the script |
| 9:13 PM | Uploaded a new screenshot showing the new segments |
| 9:21 PM | Updated the README’s description of the segmentation |

The app went live at [ore-rfm-dashboard.streamlit.app](https://ore-rfm-dashboard.streamlit.app/). The same night, at 8:15 PM, I launched my portfolio site with this project on it.

## The problems in v1

v1’s cleaning and scoring were sound. Its weakness was the last step: **adding R + F + M into one number throws away which of the three is high or low.** Very different customers end up with the same total, and the labels point marketing at the wrong people. Putting the results in front of business users on a dashboard made this impossible to ignore, because each label implies an action.

**How I caught it:** I found the problem myself on August 17, in the middle of deploying the dashboard. I had just uploaded the v1 results and added the new bar chart. I flagged the segmentation issue, rewrote `assign_segment`, and committed the change myself. Then I ran the new logic past an AI agent to verify it. (Cursor co-authored that night's portfolio update, not the segmentation change.)

### Problem 1: big spenders who had stopped buying were called “Loyal”

Customer 12346 spent £77,556.46 over 12 orders but hadn’t bought anything in 326 days. Scores: R = 2, F = 5, M = 5, total 12, so v1 called them a **Loyal Customer**. A loyal label means “keep doing what you’re doing,” but this is a high-value customer who has already gone quiet. **200 of v1’s 1,357 Loyal Customers had a Recency score of 1 or 2.** Under the memo’s priorities they are the first win-back targets, and v1’s label didn’t show that.

### Problem 2: people who had just bought were called “At Risk”

**415 of v1’s 1,453 At Risk customers had a Recency score of 4 or 5**, meaning they had bought recently. They landed in “At Risk” only because they had few orders or low spend: a brand-new customer with one small order scores something like 5 + 1 + 1 = 7. Following v1’s recommendation, a retention campaign aimed at “the 1,453 At Risk customers” would have spent money chasing people who had just shopped. They needed onboarding, not a win-back offer.

### Problem 3: “Lost” covered only the lowest possible score

v1’s Lost segment needed the lowest possible score, exactly 3 (1 + 1 + 1), so it caught only 317 customers. The “Needs Attention” group (scores 4 to 6) averaged **374 days since the last purchase.** A customer who has been gone over a year doesn’t need attention; they’re lapsed. In v2, 709 of those 1,456 customers fall under the Lost rule, bringing Lost to 1,026.

### Problem 4: a headline claim the data didn’t support

When I first launched my portfolio (August 17, 2026), the project card said the analysis “surfaced that nearly half the customer base was at risk of churn.” That came from v1’s labels: At Risk + Needs Attention + Lost = 3,226 customers (54.9%). Problems 2 and 3 show those labels mixed recent buyers with long-gone customers, so the claim wasn’t reliable. I replaced it that same night, after the segmentation rework, with the 77.2% finding.

### Problem 5: a wording error in the key finding

The v1 README said “The top 20% of customers (Champions + Loyal) drive 77.2% of all revenue.” The 77.2% figure is correct, but it belongs to the top 1,176 customers by spend. Champions + Loyal is 2,652 customers, about 45% of the base, and they hold 89.8% of revenue in v1.

### Problem 6: engineering and documentation issues

- **Hardcoded Windows paths:** the input and output files pointed at folders on my laptop, so the script failed on any other machine, including a Mac.
- **Duplicated code:** the “Data loaded” print and `df.head()` ran twice.
- **Inaccurate numbers in docs:** the first dashboard README said “500K+ transactions” instead of 1,067,371.
- **Units:** the 1,067,371 rows are invoice line items, not whole transactions, and the money is pounds, not dollars. The dashboard formatted average spend with “$” until December 2026.
- **Tool claims:** the v1 README listed SQL and Excel, but the repo contains only Python.
- **Two repos for one project:** v1 and the dashboard lived in separate repos with overlapping READMEs, so readers and resume-parsing tools treated them as two different projects.

## Feedback, fact-checks and corrections

The analysis changed in v2, and the *story about the analysis* got better through repeated fact-checks. Every public claim was eventually traced back to something in the repo. I ran these reviews myself, with AI coding assistants (Cursor in August, Claude from October on) checking each claim against the code and data.

### How the portfolio description changed

| Date | What the portfolio said | What changed and why |
| --- | --- | --- |
| Aug 17, 2026 (launch) | Two separate cards. One said I “cleaned 1M+ transactions … automated refresh, and shipped a conversational AI query interface,” with skills listing Snowflake, Power BI and Databricks Genie. The other said the analysis “surfaced that nearly half the customer base was at risk of churn.” | Starting point. One project looked like two, and some claims went beyond what the repo shows. |
| Aug 17, 2026 (same night) | “Segmented 5,878 customers … revealing that 77% of revenue comes from the top 20% of customers.” | The churn claim came out after the segmentation rework (Problem 4). |
| Oct 24, 2026 | The two cards merged into **one verified case study**: protect the 2,530 Champions and Loyal Customers (84.7% of revenue), win back the 683 Can’t Lose Them and At Risk customers (£1.66M in past spend). Snowflake, Power BI, Genie, “automated refresh” and “conversational query interface” removed. | Claims now matched the code: pandas, Streamlit, Claude API. |
| Dec 15, 2026 | Units and currency corrected: “1,067,371 retail records (invoice line items)”, not transactions, and £, not $. Snowflake, Power BI and Databricks Genie removed for good. | The data is line items from a UK retailer, and the repo shows Python, pandas, Streamlit and the Claude API only. |
| Dec 19, 2026 | The two GitHub repos merged into one, as v1 and v2. | Resume-tailoring agents kept parsing the two repos as two separate projects. |

### The self-review in the decision memo (October 24, 2026)

When I synced the latest results and wrote the decision memo, I ended it with a list of open items, written as a reviewer would:

- Update `customer_analysis_explained.txt` from the old 5-segment score bands to the 10-segment logic.
- Switch `customer_analysis.py` from hardcoded Windows paths to relative paths, so it runs on my Mac.
- Merge the two portfolio entries into one case study. Correct the claims about Snowflake, Power BI, Databricks Genie, automated refresh and a conversational query interface, unless those pieces are actually built.
- Add a README to the project folder that points to the memo, the dashboard and the synced results file.

All four were done: the first, second and fourth in the October 26 repo update, and the third in the portfolio on October 24, finalized on December 15.

## v2: the redesigned segmentation

v2 keeps everything that was right in v1 and changes one thing: **customers are segmented on two separate axes instead of one summed score.** I committed the change on August 17, 2026 at 8:45 PM, during the deployment session. In the `customer_analysis.py` diff, `assign_segment(score)` became `assign_segment(row)`.

### What stayed the same

The loading, the five cleaning rules, the RFM table and the 1 to 5 quintile scores are identical. I confirmed this by comparing the two result files: every customer’s Recency, Frequency, Monetary, R, F, M and total score match exactly. Only the Segment column differs. Both versions pass `duplicates="drop"` to each `qcut`, which merges bin edges that land on the same value instead of crashing. The October update added that detail to the explainer file.

### The two axes

- **R** = the Recency score (1 to 5): is this customer still active?
- **FM** = the average of the Frequency and Monetary scores (1 to 5, in steps of 0.5): how valuable has this customer been?

Recency gets its own axis because it is the strongest signal of whether someone is still a customer. Frequency and Monetary move together (people who order more usually spend more), so averaging them gives one clean “value” number.

### The rule set

The function checks the rules in order, and the first match wins. The order is part of the logic: active, valuable customers are claimed first, and lapsed customers are sorted by how much is at stake.

| Order | Rule | v2 segment | What it means | Group |
| --- | --- | --- | --- | --- |
| 1 | R ≥ 4 and FM ≥ 4 | Champions | Bought recently, often, and spent a lot | Active and valuable |
| 2 | R ≥ 3 and FM ≥ 3 | Loyal Customers | Fairly recent, solid value | Active and valuable |
| 3 | R ≥ 4 and FM ≥ 2 | Potential Loyalists | Recent, with some history to build on | Active and valuable |
| 4 | R ≥ 4 | New Customers | Recent but low value: likely first purchase | Active and valuable |
| 5 | R ≤ 2 and FM ≥ 4 | Can’t Lose Them | Used to be top customers, now gone quiet | Lapsed, by what’s at stake |
| 6 | R ≤ 2 and FM ≥ 3 | At Risk | Good customers who are slipping away | Lapsed, by what’s at stake |
| 7 | R = 3 and FM ≥ 2 | Needs Attention | Middling recency, some value | Cooling off |
| 8 | R = 3 | About to Sleep | Middling recency, low value | Cooling off |
| 9 | FM ≥ 2 | Hibernating | Long gone, had some value | Cooling off |
| 10 | Anything left | Lost | Long gone, low value | Cooling off |

### What this design changes

- **Separates “inactive and valuable” from “new and small.”** In v1 both could total 7 to 12. Now a lapsed big spender is “Can’t Lose Them” and a first-time buyer is “New Customers.”
- **Each segment maps to one action.** Protect, grow, onboard, win back, reactivate cheaply, or leave alone. That makes it usable by a marketing team and lets an AI or a person write a concrete recommendation per segment.
- **Uses the industry vocabulary.** Names like Champions, Can’t Lose Them, Hibernating and About to Sleep are the standard RFM segment names marketers already know.
- **Holds up when explained.** Each rule is one readable line of code, so I can walk an interviewer through why any customer landed where they did.

## v2 results and how every customer moved

v2 produced 10 segments. Two of them, Champions and Loyal Customers, hold 2,530 customers (43.0%) and 84.7% of revenue.

| v2 segment | Customers | Share of customers | Revenue (£) | Share of revenue | Average spend (£) | Average days since last purchase | Average orders |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Champions | 1,324 | 22.5% | 11,976,540.97 | 68.9% | 9,045.73 | 20.0 | 16.86 |
| Loyal Customers | 1,206 | 20.5% | 2,737,530.43 | 15.8% | 2,269.93 | 73.9 | 5.77 |
| Can’t Lose Them | 241 | 4.1% | 1,094,856.44 | 6.3% | 4,542.97 | 346.1 | 8.61 |
| At Risk | 442 | 7.5% | 569,001.57 | 3.3% | 1,287.33 | 374.8 | 3.56 |
| Hibernating | 638 | 10.9% | 361,902.99 | 2.1% | 567.25 | 417.8 | 1.91 |
| Lost | 1,026 | 17.5% | 218,050.01 | 1.3% | 212.52 | 475.7 | 1.08 |
| Potential Loyalists | 341 | 5.8% | 183,609.38 | 1.1% | 538.44 | 27.3 | 2.19 |
| Needs Attention | 230 | 3.9% | 133,546.03 | 0.8% | 580.63 | 112.1 | 2.10 |
| About to Sleep | 211 | 3.6% | 50,411.84 | 0.3% | 238.92 | 108.1 | 1.09 |
| New Customers | 219 | 3.7% | 49,354.61 | 0.3% | 225.36 | 28.5 | 1.13 |
| **Total** | **5,878** | **100%** | **17,374,804.27** | **100%** | **2,955.90** |  |  |

The labels now line up with recency. Every “active” segment averages under 75 days since the last purchase, and every “lapsed” one averages over 340 days. Compare v1, where “Needs Attention” averaged 374 days.

Relabeling is not the same as improving accuracy. No campaign has been run, so neither version’s labels have been checked against what customers did next; the proposed 60-day holdout test would be the first real measure.

### Where v1’s customers went

3,033 of 5,878 customers (51.6%) changed labels. Rows are v2 segments; columns are where those customers sat in v1.

| v2 segment ↓ / v1 segment → | Champions | Loyal Customers | At Risk | Needs Attention | Lost | v2 total |
| --- | --- | --- | --- | --- | --- | --- |
| Champions | 1,164 | 160 | 0 | 0 | 0 | 1,324 |
| Loyal Customers | 131 | 922 | 153 | 0 | 0 | 1,206 |
| Potential Loyalists | 0 | 75 | 266 | 0 | 0 | 341 |
| New Customers | 0 | 0 | 149 | 70 | 0 | 219 |
| Can’t Lose Them | 0 | 200 | 41 | 0 | 0 | 241 |
| At Risk | 0 | 0 | 442 | 0 | 0 | 442 |
| Needs Attention | 0 | 0 | 230 | 0 | 0 | 230 |
| About to Sleep | 0 | 0 | 0 | 211 | 0 | 211 |
| Hibernating | 0 | 0 | 172 | 466 | 0 | 638 |
| Lost | 0 | 0 | 0 | 709 | 317 | 1,026 |
| **v1 total** | **1,295** | **1,357** | **1,453** | **1,456** | **317** | **5,878** |

What the movement shows:

- **v1’s “At Risk” split into six v2 groups.** Only 442 of its 1,453 customers meet v2’s At Risk rule. 415 were recent buyers (266 Potential Loyalists, 149 New Customers), and the rest split across Loyal, Needs Attention, Hibernating and Can’t Lose Them.
- **200 “Loyal” customers were actually Can’t Lose Them**, the most valuable lapsed group.
- **709 “Needs Attention” customers moved to Lost**, so v2’s Lost group is more than three times v1’s (1,026 versus 317).
- **Champions stayed stable:** 1,164 of v1’s 1,295 Champions are still Champions. Both versions agree on the core of the business.

The headline finding didn’t change, because it doesn’t depend on segments: the top 20% of customers by spend still drive 77.2% of revenue.

## The decision memo: from segments to actions

Segments alone don’t tell a manager what to do on Monday, so I wrote [RFM\_Decision\_Memo.md](https://github.com/Danorete/AI-RFM-Dashboard/blob/main/RFM_Decision_Memo.md). Its bottom line: **the most urgent money is not in finding new customers. It is in the 683 Can’t Lose Them and At Risk customers, who previously spent £1,663,858.01 (9.6% of revenue) and haven’t bought in about a year on average.**

Before writing it, I synced the latest results. The memo is based on the August 18, 2026 export, synced on October 24. I moved the older March 11 export to the Trash as a recoverable backup, and pointed the dashboard at the synced file so the app and the memo show the same numbers.

### Recommendations, in priority order

1. **Win back Can’t Lose Them first** (241 customers, £1,094,856.44 past spend). They averaged 8.61 orders and £4,542.97 each, but last bought about 346 days ago. Give them personal outreach and the strongest offer, not a generic email blast.
2. **Re-engage At Risk** (442 customers, £569,001.57 past spend). Lower value (£1,287.33 average) and a similar gap (about 375 days). Use a reminder plus a modest incentive, and test discount versus no discount to learn whether the incentive actually causes the return.
3. **Protect Champions and Loyal Customers** (2,530 customers, 84.7% of revenue). Don’t discount them by default; they already buy. Give early access, reliable availability and good service, and watch repeat-purchase rate and churn. A drop here matters more than gains anywhere else.
4. **Grow Potential Loyalists (341) and onboard New Customers (219).** Both bought about 27 to 29 days ago but have only 1 to 2 orders. The goal is the second purchase: complementary product suggestions for Potential Loyalists, a simple onboarding offer for New Customers. Measure second-order rate within 60 days.
5. **Spend lightly on Hibernating and Lost** (1,664 customers, about £579,953 past spend). Low average spend (£567.25 and £212.52) and over a year since the last purchase. Low-cost reactivation only.
6. **Light touch for Needs Attention and About to Sleep** (441 customers). About 108 to 112 days since the last purchase. Product recommendations and a reminder are enough.

### Test plan

Nothing rolls out to everyone at once. For each offer, hold out a control group from the same segment, run for 60 days, and compare:

- **Primary metric:** return-purchase rate.
- **Secondary metric:** revenue per targeted customer.

Any lift claimed before a test runs is an assumption, not a result. I wrote that into the memo so no one would present a projection as a finding.

### Caveats I documented

- RFM looks backward. It shows who bought, not why, and can’t prove an offer will work.
- Quintile thresholds move with the snapshot date, so segments must be recomputed before any live campaign.
- Monetary is revenue, not profit. There is no margin, product or channel data, so the table can’t judge profitability by segment.
- The retailer is in the UK. Confirm the currency before labeling figures as dollars.
- The dashboard’s AI summary sees only segment counts. Treat it as a drafting aid; the segment rules decide who lands where.

## Cleanup and consolidation

After v2 shipped, I spent two rounds making the project reproducible, accurate and easy to read as one piece of work.

### October 26, 2026: the documentation and portability update

One commit (“Update RFM writeup, paths, and README to 10-segment version”) changed four files, adding 240 lines and removing 35:

- **`customer_analysis.py`:** replaced both hardcoded Windows paths with `BASE_DIR = Path(__file__).resolve().parent`, so the script finds its files on any machine, including my Mac.
- **`customer_analysis_explained.txt`:** rewritten from the 5-band logic to the 10-segment logic. It now includes the full `assign_segment` code, a plain-English explanation of R versus FM, a results table checked against the current CSV, the customer count behind the 77.2% finding (now 1,176, per the 80th-percentile threshold), and why `duplicates="drop"` is there.
- **`README.md`:** grew from about 35 lines to over 100. New sections: dataset and cleaning, RFM method, a segments and key findings table, setup that works from a fresh clone, how to regenerate the results (the 95 MB raw file isn’t in the repo), links and caveats.
- **`RFM_Decision_Memo.md`:** added (72 lines), described above.

### December 19, 2026: merging the two repos into v1 and v2

Resume-tailoring agents kept reading `Customer-Purchase-Behavior-Analysis` and `AI-RFM-Dashboard` as two separate projects. I merged them into one:

- **Home repo:** `AI-RFM-Dashboard`. The live Streamlit app deploys from its root, so the v2 files stayed exactly where they were and the demo kept working with no redeploy.
- **New `v1-original-analysis/` folder:** the original 5-segment script, its `rfm_results.csv`, and a README. The README explains v1, its results, and why v2 replaced it, using customer 12346 as the example. The v1 script got relative paths and lost its duplicated print lines; the analysis logic is untouched.
- **Root README:** a new “Project Versions” table says plainly that this is one project in two versions.
- **Old repo:** its README now reads “Moved: this is v1 of AI-RFM-Dashboard” and links to the new home. The original files stay for history, and the repo is set to be archived.
- **Housekeeping:** `__pycache__/` added to `.gitignore`.

The changes went up as draft pull requests: [Danorete/AI-RFM-Dashboard#1](https://github.com/Danorete/AI-RFM-Dashboard/pull/1), to merge first, and [Danorete/Customer-Purchase-Behavior-Analysis#1](https://github.com/Danorete/Customer-Purchase-Behavior-Analysis/pull/1).

## Full timeline

The project ran about a year, from January 2026 to the repo merge (December 19, 2026). Dates come from Git commit history; newest first.

| Date (2026) | Where | What happened |
| --- | --- | --- |
| Dec 19 | Both repos | Merged into one project: v1 moved to `v1-original-analysis/`, the old repo turned into a pointer; draft PRs opened |
| Dec 15 | Portfolio | Units (line items, not transactions) and currency (£) corrected; tool claims not backed by the repo removed |
| Oct 26 | Dashboard repo | Relative paths; explainer rewritten for 10 segments; README expanded; decision memo added |
| Oct 24 | Portfolio and local files | Results synced from the Aug 18 export; two portfolio cards merged into one verified case study |
| Aug 18 | Local files | The results export that the memo and dashboard use |
| Aug 17, 9:04 to 9:21 PM | Dashboard repo | New 10-segment results, screenshot and README description uploaded |
| Aug 17, 8:45 PM | Dashboard repo | **v2 begins:** `assign_segment` rewritten to the R versus FM pattern |
| Aug 17, 8:15 PM | Portfolio | Portfolio launched with two RFM cards; same night, the “nearly half at risk of churn” claim replaced |
| Aug 17, 7:15 to 8:42 PM | Dashboard repo | requirements.txt, results file, Altair chart, live demo link, screenshot, dataset size fix; app deployed to Streamlit Community Cloud |
| Mar 22 | Dashboard repo | `AI-RFM-Dashboard` created: Streamlit app, Claude insights, explainer, README |
| Mar 11 | v1 repo | `Customer-Purchase-Behavior-Analysis` published: script, results, README |
| Jan to Mar | Local (PyCharm) | Data download, exploration, cleaning and RFM build |

## Limits, lessons and next steps

### Known limits of the current version

- **The data is a snapshot.** The dataset ends in December 2011. Segments describe that moment and would need recomputing on live data.
- **Revenue, not profit.** Without cost data, a high-spend customer isn’t necessarily a profitable one.
- **No proof of impact yet.** The memo’s offers are hypotheses until a 60-day holdout test runs.
- **The AI summary sees only counts.** It can’t see averages or recency, so its advice is generic compared with the memo.
- **No automated tests** check that segments sum to 5,878 customers and £17,374,804.27, though I verified this by hand.

### What I learned

1. **A model can be technically correct and still mislead.** v1’s code had no bugs; the summed score simply answered the wrong question. A label is only as good as the action it implies.
2. **Check results against the business meaning, not just the math.** “At Risk” customers who bought last week were a sign the logic was off. Checking averages per segment, such as days since last purchase, catches this fast.
3. **Keep the version that was wrong, and explain why it changed.** Showing v1 next to v2, with the 3,033 customers that moved, is stronger evidence of skill than showing v2 alone.
4. **Separate analysis from presentation.** Scoring once into a results file kept the dashboard fast, cheap to host and easy to change.
5. **Every public claim must trace to the repo.** Units (line items, not transactions), currency (£, not $) and tools (only what’s committed) were each corrected because of this rule.
6. **Keep AI on a short leash.** Claude gets aggregate counts only, its output is labeled a drafting aid, and the rules, not the model, decide segments.

### Next steps

- [ ] Archive the original `Customer-Purchase-Behavior-Analysis` repo now that it points here.
- [ ] Send the AI richer inputs (average spend, recency and orders per segment) so its advice matches the memo.
- [ ] Add a small pytest suite: segment counts sum to 5,878, revenue sums to £17,374,804.27, every customer gets exactly one segment.
- [ ] Add the v1 versus v2 comparison table to the dashboard as its own page.

## What the project led to

This project helped me land an incoming internship as a **Finance Intern on KaMin's Financial Planning & Analysis team** (January to April 2027), a role built around KPIs and metrics. I haven't formally presented it, but I bring it up in interviews whenever segmentation or metrics come up.

- **In the KaMin interview,** I used it in my "tell me about yourself" answer: the segmentation dashboard and the finding that the top 20% of customers drive 77.2% of revenue. I also talked about my Spotify listening dashboard and my Money Agent budgeting app.
- **Feedback:** other recruiters and mentors didn't give much specific feedback on the project. The KaMin interview was the one conversation where it got real engagement: the interviewers showed interest in the 77.2% revenue concentration finding and the change from five customer groups to ten.
- **What I took from it:** the scope of this project, from cleaning a million rows to turning segments into a decision memo, gave me concrete examples of KPI and segmentation work to talk through in interviews.
