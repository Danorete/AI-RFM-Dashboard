"""Exploratory checks on the segments. Needs online_retail_II.csv. Writes the tables in validation/.

1. Backtest: score customers using only the data before a past date, then see who bought next.
2. Stability: how many customers keep the same label 90 days later.
3. Sensitivity: how much the results move under other cleaning choices.
"""
from statistics import NormalDist

import numpy as np
import pandas as pd

import customer_analysis as ca

OUT = ca.BASE_DIR / "validation"
CUTOFFS = ["2010-12-01", "2011-03-01", "2011-06-01", "2011-09-01"]


def score_as_of(df, date):
    """Segments using only rows before `date`."""
    return ca.add_scores(ca.build_rfm(df[df["InvoiceDate"] < date], [])).set_index("Customer ID")


def five_bands(rfm_score):
    """v1's rule: five bands cut from the total score."""
    names = ["Lost", "Needs Attention", "At Risk", "Loyal Customers", "Champions"]
    return pd.cut(rfm_score, [2, 3, 6, 9, 12, 15], labels=names).astype(str)


def bought_within(df, customers, date, days):
    """True for each customer with a purchase in the `days` starting at `date`."""
    window = df[(df["Quantity"] > 0) & (df["InvoiceDate"] >= date)
                & (df["InvoiceDate"] < date + pd.Timedelta(days=days))]
    return pd.Series(customers.isin(window["Customer ID"]), index=customers)


def ranking_score(predicted, bought):
    """Chance that a customer who bought was ranked above one who did not (AUC). 0.5 is a coin flip."""
    ranks, buyers = predicted.rank(), bought.sum()
    return (ranks[bought].sum() - buyers * (buyers + 1) / 2) / (buyers * (len(bought) - buyers))


def backtest(df):
    """Return rate per group at each date, and how well each version ranks customers.

    A version is ranked using the return rates its groups had at the previous date, never its own.
    """
    rates, ranking, previous = [], [], None
    for date in map(pd.Timestamp, CUTOFFS):
        rfm = score_as_of(df, date)
        versions = {"v1 (5 bands)": five_bands(rfm["RFM_Score"]), "v2 (10 segments)": rfm["Segment"]}
        bought = {days: bought_within(df, rfm.index, date, days) for days in (60, 90)}
        for version, group in versions.items():
            table = pd.DataFrame({"Customers": group.value_counts(),
                                  "Bought within 60 days": bought[60].groupby(group).mean(),
                                  "Bought within 90 days": bought[90].groupby(group).mean()})
            table.index.name = "Group"
            rates.append(table.reset_index().assign(Date=date.date().isoformat(), Version=version))
        if previous:
            ranking += [(date.date().isoformat(), version, ranking_score(group.map(previous[version]), bought[90]))
                        for version, group in versions.items()]
        previous = {version: bought[90].groupby(group).mean() for version, group in versions.items()}
    rates = pd.concat(rates)[["Date", "Version", "Group", "Customers", "Bought within 60 days", "Bought within 90 days"]]
    return rates.round(4), pd.DataFrame(ranking, columns=["Date", "Version", "Ranking score"]).round(3)


def stability(df, days=90):
    """Share of customers whose label is unchanged `days` later, per starting segment."""
    end = df.loc[df["Quantity"] > 0, "InvoiceDate"].max() + pd.Timedelta(seconds=1)
    both = score_as_of(df, end - pd.Timedelta(days=days)).join(
        score_as_of(df, end).add_suffix("_later"), how="inner")
    same = both["Segment"] == both["Segment_later"]
    table = same.groupby(both["Segment"]).agg(Customers="size", Kept="mean")
    table.loc["All customers"] = [len(both), same.mean()]
    return table.astype({"Customers": int}).round(4).reset_index()


def drop_full_reversals(df):
    """Remove each cancellation line together with one earlier sale of the same customer, item and quantity."""
    sales, matched = {}, []
    for line in df.sort_values("InvoiceDate", kind="stable").itertuples():
        key = (line[df.columns.get_loc("Customer ID") + 1], line.StockCode, abs(line.Quantity))
        if line.Quantity > 0:
            sales.setdefault(key, []).append(line.Index)
        elif sales.get(key):
            matched += [line.Index, sales[key].pop()]
    return df.drop(index=matched)


def drop_unmatched_cancellations(df):
    """Remove cancellations of items the customer never bought in this data."""
    pairs = pd.MultiIndex.from_frame(df[["Customer ID", "StockCode"]].astype(str))
    return df[(df["Quantity"] > 0) | pairs.isin(pairs[df["Quantity"] > 0])]


def sensitivity(raw, df):
    """Headline results under other cleaning choices, and how many customers change label."""
    is_product = raw["StockCode"].astype(str).str.match(r"\d{5}")
    every_row_unique = raw.assign(Description=np.arange(len(raw)))
    choices = {
        "Published method": df,
        "Leave out postage, discounts and adjustments": ca.clean(raw[is_product])[0],
        "Keep exact duplicate rows": ca.clean(every_row_unique)[0],
        "Leave out unmatched cancellations": drop_unmatched_cancellations(df),
        "Remove sales that were fully reversed": drop_full_reversals(df),
    }
    rows, base = [], None
    for name, data in choices.items():
        rfm = ca.add_scores(ca.build_rfm(data, [])).set_index("Customer ID")
        base = rfm if base is None else base
        both = base.join(rfm.add_suffix("_new"), how="inner")
        rows.append((name, len(rfm), rfm["Monetary"].sum().round(2), round(ca.top_customer_share(rfm)[1], 4),
                     int((both["Segment"] != both["Segment_new"]).sum())))
    return pd.DataFrame(rows, columns=["Choice", "Customers", "Net revenue", "Top 20% share", "Labels changed"])


def smallest_detectable_lift(base_rate, per_group, confidence=0.95, power=0.80):
    """Smallest rise in return rate that a two-group test of this size would reliably detect."""
    z = NormalDist().inv_cdf((1 + confidence) / 2) + NormalDist().inv_cdf(power)
    for lift in np.arange(0.001, 1 - base_rate, 0.001):
        treated = base_rate + lift
        if lift >= z * np.sqrt((base_rate * (1 - base_rate) + treated * (1 - treated)) / per_group):
            return round(float(lift), 3)
    raise ValueError("No detectable lift at this group size")


def run(raw):
    df, _ = ca.clean(raw)
    rates, ranking = backtest(df)
    return {"backtest": rates, "ranking": ranking, "stability": stability(df), "sensitivity": sensitivity(raw, df)}


if __name__ == "__main__":
    for name, table in run(ca.load_raw()).items():
        table.to_csv(OUT / f"{name}.csv", index=False)
        print(f"\n{name}\n{table.to_string(index=False)}")
