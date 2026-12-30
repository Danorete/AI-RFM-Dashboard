"""RFM pipeline for the UCI Online Retail II dataset.

Reads online_retail_II.csv, nets cancellations against each customer's spend,
scores Recency, Frequency and Monetary value from 1 to 5, and assigns 10 segments.
Writes rfm_results.csv (one row per customer) and cleaning_audit.csv (what was
removed at each step, in rows and pounds).
"""
from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_FILE = BASE_DIR / "online_retail_II.csv"


def load_raw():
    if not RAW_FILE.exists():
        raise SystemExit(f"{RAW_FILE.name} not found. See 'Rebuild the results' in README.md.")
    return pd.read_csv(RAW_FILE, encoding="latin-1")


# ============================================================
# STEP 1: DATES
# ============================================================
def parse_dates(dates):
    """Read year-first dates. Unreadable dates become NaT; 03/04/2011 style dates stop the run."""
    text = dates.astype("string").str.strip()
    if text.str.match(r"^\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4}").any():
        raise ValueError(
            "InvoiceDate has dates like 03/04/2011, which could be 3 April or March 4. "
            "Convert the column to YYYY-MM-DD first."
        )
    return pd.to_datetime(text, errors="coerce", format="ISO8601")


# ============================================================
# STEP 2: CLEAN THE DATA
# ============================================================
def clean(raw):
    """Return usable line items (purchases and cancellations) and an audit of every removal."""
    df = raw.copy()
    df["TotalPrice"] = df["Quantity"] * df["Price"]
    audit = [("Raw rows", len(df), df["TotalPrice"].sum())]

    def drop(mask, reason):
        nonlocal df
        audit.append((reason, -int(mask.sum()), -df.loc[mask, "TotalPrice"].sum()))
        df = df[~mask]

    drop(df["Customer ID"].isna(), "No Customer ID")
    drop(df.duplicated(), "Exact duplicate row")
    df = df.assign(InvoiceDate=parse_dates(df["InvoiceDate"]))
    drop(df["InvoiceDate"].isna(), "Unreadable date")
    # A price of zero or less is an adjustment. A zero quantity moves nothing.
    drop(df["Price"].isna() | (df["Price"] <= 0) | df["Quantity"].isna() | (df["Quantity"] == 0),
         "Price not above zero, or no quantity")
    # Negative quantities stay. They are cancellations and must offset the original sale.
    return df, audit


# ============================================================
# STEP 3: BUILD THE RFM TABLE
# ============================================================
def build_rfm(df, audit):
    """One row per customer. Spend is net of cancellations; orders and dates come from purchase rows only.

    A purchase that was later cancelled still counts as an order, because the data does not link the two rows.
    """
    purchases = df[df["Quantity"] > 0]
    # Reference date: one day after the last purchase in the data
    reference_date = purchases["InvoiceDate"].max() + pd.Timedelta(days=1)

    rfm = purchases.groupby("Customer ID").agg(
        LastPurchase=("InvoiceDate", "max"),
        Frequency=("Invoice", "nunique"),
    )
    rfm["Recency"] = (reference_date - rfm["LastPurchase"]).dt.days
    rfm["Monetary"] = df.groupby("Customer ID")["TotalPrice"].sum().round(2)

    # Customers who cancelled everything they bought have no value to score
    rfm = rfm[rfm["Monetary"] > 0]
    gone = ~df["Customer ID"].isin(rfm.index)
    audit.append(("Customer with no net spend", -int(gone.sum()), -df.loc[gone, "TotalPrice"].sum()))
    audit.append(("Usable rows", int((~gone).sum()), df.loc[~gone, "TotalPrice"].sum()))
    return rfm.reset_index()[["Customer ID", "Recency", "Frequency", "Monetary"]]


# ============================================================
# STEP 4: SCORE AND SEGMENT
# ============================================================
def score(values):
    """Score 1 to 5 by percentile rank. Customers with the same value always get the same score."""
    percentile = values.rank(method="average") / len(values)
    return np.ceil((percentile * 5).round(9)).clip(1, 5).astype(int)


def assign_segment(row):
    """Recency score (R) against the average of the Frequency and Monetary scores (FM)."""
    r = row["R_Score"]
    fm = (row["F_Score"] + row["M_Score"]) / 2
    repeat_buyer = row["Frequency"] > 1

    # Active and valuable. One order is not loyalty, however large it was.
    if r >= 4 and fm >= 4 and repeat_buyer:
        return "Champions"
    if r >= 3 and fm >= 3 and repeat_buyer:
        return "Loyal Customers"
    if r >= 4 and fm >= 2:
        return "Potential Loyalists"
    if r >= 4:
        return "New Customers"

    # Lapsed, ordered by what's at stake
    if r <= 2 and fm >= 4:
        return "Can't Lose Them"
    if r <= 2 and fm >= 3:
        return "At Risk"

    # Cooling off
    if r == 3 and fm >= 2:
        return "Needs Attention"
    if r == 3:
        return "About to Sleep"
    if fm >= 2:
        return "Hibernating"
    return "Lost"


def add_scores(rfm):
    rfm = rfm.copy()
    rfm["R_Score"] = score(-rfm["Recency"])  # fewer days since purchase is better
    rfm["F_Score"] = score(rfm["Frequency"])
    rfm["M_Score"] = score(rfm["Monetary"])
    rfm["RFM_Score"] = rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]
    rfm["Segment"] = rfm.apply(assign_segment, axis=1)
    return rfm


# ============================================================
# STEP 5: KEY INSIGHT
# ============================================================
def top_customer_share(rfm, share=0.20):
    """Number of customers in the top share by spend, and the revenue share they hold."""
    count = int(np.ceil(len(rfm) * share))
    top = rfm["Monetary"].sort_values(ascending=False).head(count)
    return count, top.sum() / rfm["Monetary"].sum()


def run(raw):
    df, audit = clean(raw)
    rfm = add_scores(build_rfm(df, audit))
    audit = pd.DataFrame(audit, columns=["Step", "Rows", "Amount"]).round(2)
    audit["Amount"] += 0.0  # shows -0.0 as 0.0
    return rfm, audit


if __name__ == "__main__":
    print("Loading data... this may take a moment due to file size.")
    rfm, audit = run(load_raw())
    count, revenue_share = top_customer_share(rfm)

    print(audit.to_string(index=False))
    print(f"\nCustomers: {len(rfm):,}")
    print(f"Net revenue: £{rfm['Monetary'].sum():,.2f}")
    print(f"Top 20% ({count:,} customers) hold {revenue_share:.1%} of net revenue")
    print(f"\n{rfm['Segment'].value_counts()}")

    rfm.to_csv(BASE_DIR / "rfm_results.csv", index=False)
    audit.to_csv(BASE_DIR / "cleaning_audit.csv", index=False)
    print("\nSaved rfm_results.csv and cleaning_audit.csv")
