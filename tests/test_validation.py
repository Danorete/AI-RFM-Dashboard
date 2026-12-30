"""Checks for the raw data conversion, validate_segments.py and the figures quoted from it."""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import convert_raw_data
import customer_analysis as ca
import validate_segments as vs


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def table(name):
    return pd.read_csv(ROOT / "validation" / f"{name}.csv")


def sales(rows):
    df = pd.DataFrame(rows, columns=["Customer ID", "Invoice", "InvoiceDate", "StockCode", "Quantity", "Price"])
    return df.assign(InvoiceDate=pd.to_datetime(df["InvoiceDate"]), TotalPrice=df["Quantity"] * df["Price"])


def test_conversion_keeps_every_sheet_in_order(tmp_path):
    source, target = tmp_path / "raw.xlsx", tmp_path / "raw.csv"
    with pd.ExcelWriter(source) as book:
        pd.DataFrame({"Invoice": ["1", "C2"], "Price": [1.5, 2.0]}).to_excel(book, sheet_name="Year 1", index=False)
        pd.DataFrame({"Invoice": ["3"], "Price": [3.0]}).to_excel(book, sheet_name="Year 2", index=False)
    assert convert_raw_data.convert(source, target) == 3
    assert pd.read_csv(target)["Invoice"].tolist() == ["1", "C2", "3"]


def test_backtest_scores_use_only_earlier_rows():
    past = [(i, f"P{i}", f"2011-01-{i:02d}", "X", 1, 10.0 * i) for i in range(1, 11)]
    future = [(1, "F1", "2011-03-01", "X", 99, 99.0), (77, "F2", "2011-02-01", "X", 1, 5.0)]
    date = pd.Timestamp("2011-02-01")
    pd.testing.assert_frame_equal(vs.score_as_of(sales(past + future), date), vs.score_as_of(sales(past), date))


def test_bought_within_counts_purchases_inside_the_window_only():
    df = sales([(1, "a", "2011-02-01", "X", 1, 1.0), (2, "b", "2011-01-31", "X", 1, 1.0),
                (3, "c", "2011-04-02", "X", 1, 1.0), (4, "C4", "2011-02-05", "X", -1, 1.0)])
    result = vs.bought_within(df, pd.Index([1, 2, 3, 4]), pd.Timestamp("2011-02-01"), 60)
    assert result.tolist() == [True, False, False, False]


@pytest.mark.parametrize("predicted,expected", [([1, 2, 3, 4], 1.0), ([4, 3, 2, 1], 0.0), ([1, 1, 1, 1], 0.5)])
def test_ranking_score(predicted, expected):
    assert vs.ranking_score(pd.Series(predicted), pd.Series([False, False, True, True])) == expected


def test_cancellation_matching():
    df = sales([(1, "a", "2011-01-01", "X", 5, 1.0), (1, "C1", "2011-01-02", "X", -5, 1.0),   # full reversal
                (1, "b", "2011-01-03", "Y", 5, 1.0), (1, "C2", "2011-01-04", "Y", -2, 1.0),   # part cancelled
                (1, "C3", "2011-01-05", "Z", -1, 1.0)])                                       # never bought
    assert vs.drop_full_reversals(df)["Invoice"].tolist() == ["b", "C2", "C3"]
    assert vs.drop_unmatched_cancellations(df)["Invoice"].tolist() == ["a", "C1", "b", "C2"]


def test_memo_quotes_the_correct_test_limits():
    memo = read("RFM_Decision_Memo.md")
    for per_group, points in ((219 // 2, 17), (642 // 2, 10)):
        assert round(vs.smallest_detectable_lift(0.20, per_group) * 100) == points
        assert f"about {points} percentage points" in memo


def test_memo_quotes_the_correct_customer_counts():
    rfm = pd.read_csv(ROOT / "rfm_results.csv")
    memo = read("RFM_Decision_Memo.md")
    orders = {name: group["Frequency"] for name, group in rfm.groupby("Segment")}
    growing, new = orders["Potential Loyalists"], orders["New Customers"]
    assert f"{(growing > 1).sum()} of {len(growing)} already have two or more orders" in memo
    assert f"{(new == 1).sum()} of {len(new)} have ordered once" in memo
    lapsed = rfm.loc[rfm["Segment"] == "Can't Lose Them", "Monetary"]
    assert f"Ten customers hold {lapsed.nlargest(10).sum() / lapsed.sum():.0%} of" in memo


def test_readme_quotes_the_correct_score_cutoffs():
    rfm, readme = pd.read_csv(ROOT / "rfm_results.csv"), read("README.md")

    def span(metric, column, score, style):
        values = rfm.loc[rfm[column] == score, metric]
        return " to ".join(dict.fromkeys(style.format(v) for v in (values.min(), values.max())))

    for score in range(1, 6):
        assert (f"| {score} | {span('Recency', 'R_Score', score, '{:,.0f}')} "
                f"| {span('Frequency', 'F_Score', score, '{:,.0f}')} "
                f"| {span('Monetary', 'M_Score', score, '£{:,.2f}')} |") in readme


def test_documents_quote_the_backtest():
    page, readme, memo = read("validation/README.md"), read("README.md"), read("RFM_Decision_Memo.md")
    current = table("backtest").query("Version == 'v2 (10 segments)'")

    def span(segment, days):
        rates = current.loc[current["Group"] == segment, f"Bought within {days} days"]
        return f"{rates.min():.0%} to {rates.max():.0%}"

    for segment in current["Group"].unique():
        assert f"| {segment} | {span(segment, 60)} | {span(segment, 90)} |" in page
    assert span("Champions", 90) + " of Champions" in readme
    assert span("Lost", 90) + " of Lost" in readme
    assert span("Can't Lose Them", 60) + " of Can't Lose Them" in memo
    for date, scores in table("ranking").groupby("Date")["Ranking score"]:
        assert f"| {date} | " + " | ".join(f"{s:.3f}" for s in scores) + " |" in page


def test_documents_quote_stability_and_sensitivity():
    page = read("validation/README.md")
    for segment, customers, kept in table("stability").itertuples(index=False):
        name = f"**{segment}**" if segment == "All customers" else segment
        assert f"| {name} | {customers:,} | {kept:.1%} |" in page
        if segment == "All customers":
            for document in ("README.md", "RFM_Decision_Memo.md"):
                assert f"only {kept:.1%} of customers kept the same label" in read(document).replace("Only", "only")
    for choice, customers, revenue, share, changed in table("sensitivity").itertuples(index=False):
        assert f"| {choice} | {customers:,} | £{revenue:,.2f} | {share:.1%} | {changed:,} |" in page


@pytest.mark.skipif(not ca.RAW_FILE.exists(), reason="needs online_retail_II.csv")
def test_full_run_reproduces_the_validation_tables():
    for name, result in vs.run(ca.load_raw()).items():
        pd.testing.assert_frame_equal(result.reset_index(drop=True), table(name), check_dtype=False)
