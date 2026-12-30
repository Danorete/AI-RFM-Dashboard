"""Turn the UCI download (online_retail_II.xlsx, one sheet per year) into online_retail_II.csv.

Needs openpyxl (pip install -r requirements-dev.txt). Takes about a minute.
"""
from pathlib import Path

import pandas as pd

from customer_analysis import RAW_FILE


def convert(source, target):
    """Stack every sheet, in workbook order, into one CSV. Returns the number of rows."""
    sheets = pd.read_excel(source, sheet_name=None, engine="openpyxl")
    rows = pd.concat(sheets.values(), ignore_index=True)
    rows.to_csv(target, index=False)
    return len(rows)


if __name__ == "__main__":
    source = Path(RAW_FILE).with_suffix(".xlsx")
    if not source.exists():
        raise SystemExit(f"{source.name} not found. See 'Rebuild the results' in README.md.")
    print("Converting... this takes about a minute.")
    print(f"Saved {convert(source, RAW_FILE):,} rows to {RAW_FILE.name}")
