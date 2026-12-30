"""Run with: pytest

The raw dataset is too large for this repo, so most tests use small hand-made tables.
Tests marked as needing raw data run only if online_retail_II.csv is in the repo root.
"""
import re
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import customer_analysis as ca


def shop(rows):
    """Build raw data from (customer, invoice, date, quantity, price), plus 10 ordinary customers."""
    filler = [(900 + i, f"F{i}", f"2011-01-{i + 1:02d} 10:00:00", 1, 10.0 + i) for i in range(10)]
    df = pd.DataFrame(rows + filler, columns=["Customer ID", "Invoice", "InvoiceDate", "Quantity", "Price"])
    return df.assign(StockCode="X", Description="Item", Country="UK")


def results(rows):
    rfm, audit = ca.run(shop(rows))
    return rfm.set_index("Customer ID"), audit.set_index("Step")


def test_cancellation_is_netted_and_does_not_count_as_a_purchase():
    rfm, _ = results([(1, "1", "2011-01-05 10:00:00", 10, 5.0), (1, "2", "2011-01-06 10:00:00", 2, 5.0),
                      (1, "C3", "2011-01-10 10:00:00", -10, 5.0)])
    assert rfm.loc[1, "Monetary"] == 10
    assert rfm.loc[1, "Frequency"] == 2
    assert rfm.loc[1, "Recency"] == 5  # from the 6 Jan purchase, not the 10 Jan cancellation


def test_fully_cancelled_order_still_counts_toward_frequency_and_recency():
    # Known limitation: the cancellation row is not an order, but the sale it cancels still is.
    rfm, _ = results([(1, "1", "2011-01-02 10:00:00", 2, 5.0), (1, "2", "2011-01-08 10:00:00", 10, 5.0),
                      (1, "C3", "2011-01-09 10:00:00", -10, 5.0)])
    assert rfm.loc[1, "Monetary"] == 10  # only order 1 is left
    assert rfm.loc[1, "Frequency"] == 2  # orders 1 and 2, but not C3
    assert rfm.loc[1, "Recency"] == 3  # from order 2 on 8 Jan, not order 1 on 2 Jan or C3 on 9 Jan


def test_customer_12346_order_cancelled_minutes_later_is_not_a_big_spender():
    # Two real rows from the public dataset: 74,215 units bought, then cancelled 16 minutes later.
    rfm, audit = results([(12346, "541431", "2011-01-18 10:01:00", 74215, 1.04),
                          (12346, "C541433", "2011-01-18 10:17:00", -74215, 1.04)])
    assert 12346 not in rfm.index
    assert audit.loc["Customer with no net spend", "Rows"] == -2


@pytest.mark.parametrize("bad", [
    (None, "1", "2011-01-05 10:00:00", 1, 99.0),     # no customer
    (1, "1", "not a date", 1, 99.0),                 # unreadable date
    (1, "1", "2011-01-05 10:00:00", 1, -99.0),       # negative price
    (1, "1", "2011-01-05 10:00:00", 1, 0.0),         # free item
    (1, "1", "2011-01-05 10:00:00", 0, 99.0),        # no quantity
    (1, "C1", "2011-01-05 10:00:00", -1, 99.0),      # cancellation with no sale
])
def test_unusable_rows_never_reach_the_results(bad):
    rfm, _ = results([bad])
    assert len(rfm) == 10 and rfm["Monetary"].sum() == 145


def test_duplicates_count_once():
    row = (1, "1", "2011-01-05 10:00:00", 1, 99.0)
    assert results([row, row])[0].loc[1, "Monetary"] == 99


def test_ambiguous_dates_stop_the_run():
    with pytest.raises(ValueError, match="could be"):
        ca.run(shop([(1, "1", "03/04/2011", 1, 9.0)]))


def test_ties_share_a_score_and_row_order_does_not_matter():
    raw = shop([(i, f"O{i}", "2011-01-05 10:00:00", 1, 20.0) for i in range(1, 60)])
    first, _ = ca.run(raw)
    second, _ = ca.run(raw.sample(frac=1, random_state=7))
    pd.testing.assert_frame_equal(first, second)
    for metric, column in {"Recency": "R_Score", "Frequency": "F_Score", "Monetary": "M_Score"}.items():
        assert first.groupby(metric)[column].nunique().max() == 1


def test_scoring_survives_everyone_being_identical():
    assert set(ca.score(pd.Series([1] * 50))) == {3}  # the old pd.qcut version could crash on ties


def test_scores_split_distinct_values_into_equal_fifths():
    assert ca.score(pd.Series(range(100))).value_counts().to_dict() == {1: 20, 2: 20, 3: 20, 4: 20, 5: 20}


@pytest.mark.parametrize("r,f,m,orders,expected", [
    (5, 5, 5, 9, "Champions"), (3, 3, 3, 2, "Loyal Customers"), (4, 2, 2, 2, "Potential Loyalists"),
    (5, 1, 2, 1, "New Customers"), (2, 4, 4, 9, "Can't Lose Them"), (1, 3, 3, 3, "At Risk"),
    (3, 2, 2, 2, "Needs Attention"), (3, 1, 2, 1, "About to Sleep"), (2, 2, 2, 2, "Hibernating"),
    (1, 1, 1, 1, "Lost"),
    (5, 1, 5, 1, "Potential Loyalists"), (3, 1, 5, 1, "Needs Attention"),  # one big order is not loyalty
])
def test_segment_rules(r, f, m, orders, expected):
    assert ca.assign_segment({"R_Score": r, "F_Score": f, "M_Score": m, "Frequency": orders}) == expected


# ---------- the committed results and the documents that quote them ----------
@pytest.fixture(scope="module")
def saved():
    return pd.read_csv(ROOT / "rfm_results.csv"), pd.read_csv(ROOT / "cleaning_audit.csv").set_index("Step")


def test_saved_revenue_reconciles_to_the_cleaned_data(saved):
    rfm, audit = saved
    steps = audit.drop(index="Usable rows")
    assert steps["Rows"].sum() == audit.loc["Usable rows", "Rows"]
    assert steps["Amount"].sum() == pytest.approx(audit.loc["Usable rows", "Amount"], abs=0.05)
    # Customer totals are rounded to the penny, so allow a few pence across all customers
    assert rfm["Monetary"].sum() == pytest.approx(audit.loc["Usable rows", "Amount"], abs=0.10)


def test_saved_customers_are_valid(saved):
    rfm, _ = saved
    assert rfm["Customer ID"].is_unique and (rfm["Monetary"] > 0).all()
    assert 12346 not in set(rfm["Customer ID"])
    pd.testing.assert_series_equal(rfm["Segment"], rfm.apply(ca.assign_segment, axis=1), check_names=False)


@pytest.mark.parametrize("name", ["README.md", "RFM_Decision_Memo.md", "PROJECT_STORY.md",
                                  "customer_analysis_explained.txt"])
def test_documents_quote_the_saved_results(saved, name):
    rfm, audit = saved
    text = (ROOT / name).read_text(encoding="utf-8").replace("\u2019", "'")
    total = rfm["Monetary"].sum()
    count, share = ca.top_customer_share(rfm)
    for fact in (f"{len(rfm):,}", f"{audit.loc['Usable rows', 'Rows']:,}", f"{total:,.2f}", f"{share:.1%}", f"{count:,}"):
        assert fact in text, f"{name} is missing {fact}"
    for segment, group in rfm.groupby("Segment"):
        rows = [line for line in text.splitlines()
                if re.match(rf"[|\s]*{segment}\s", line) and f"{group['Monetary'].mean():,.2f}" in line]
        assert any(f"{len(group):,}" in r and f"{group['Monetary'].sum() / total:.1%}" in r for r in rows), \
            f"{name} has no correct row for {segment}"


@pytest.mark.skipif(not ca.RAW_FILE.exists(), reason="needs online_retail_II.csv")
def test_full_run_reproduces_the_saved_results(saved):
    rfm, audit = ca.run(pd.read_csv(ca.RAW_FILE, encoding="latin-1"))
    pd.testing.assert_frame_equal(rfm, saved[0], check_dtype=False)
    pd.testing.assert_frame_equal(audit.set_index("Step"), saved[1], check_dtype=False)


@pytest.mark.skipif(not ca.RAW_FILE.exists(), reason="needs online_retail_II.csv")
def test_documents_quote_the_correct_limitations(saved):
    df, _ = ca.clean(pd.read_csv(ca.RAW_FILE, encoding="latin-1"))
    df = df[df["Customer ID"].isin(saved[0]["Customer ID"])]  # scored customers only
    bought = set(zip(*df.loc[df["Quantity"] > 0, ["Customer ID", "StockCode"]].to_numpy().T))
    cancelled = df[df["Quantity"] < 0]
    unmatched = cancelled[[pair not in bought for pair in zip(cancelled["Customer ID"], cancelled["StockCode"])]]
    # Product codes start with five digits. Postage, discounts and adjustments do not.
    other = df[~df["StockCode"].astype(str).str.match(r"\d{5}")]
    for name in ("README.md", "RFM_Decision_Memo.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert f"{len(unmatched):,} cancellation lines (£{-unmatched['TotalPrice'].sum():,.2f})" in text
        assert f"add £{other['TotalPrice'].sum():,.2f}" in text
