"""Data cleaning for the Online Retail dataset (UCI).

Run `python clean_data.py` to regenerate `data/cleaned_retail.csv` from
`data/Online Retail.xlsx`. The dashboard (app.py) also imports `clean_raw_data`
as a fallback when the cleaned CSV is missing.

Every cleaning decision is applied in `clean_raw_data` and counted in the
returned log so that nothing is dropped silently.
"""
from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_PATH = BASE_DIR / "data" / "Online Retail.xlsx"
CLEAN_PATH = BASE_DIR / "data" / "cleaned_retail.csv"

# StockCodes that are fees / postage / manual entries, not merchandise.
NON_PRODUCT_CODES = {
    "POST", "DOT", "M", "C2", "D", "S", "B", "PADS",
    "BANK CHARGES", "AMAZONFEE", "CRUK",
}

REQUIRED_COLUMNS = [
    "InvoiceNo", "StockCode", "Description", "Quantity",
    "InvoiceDate", "UnitPrice", "CustomerID", "Country",
]


def clean_raw_data(raw: pd.DataFrame) -> tuple[pd.DataFrame, list[tuple[str, int]]]:
    """Clean the raw retail data. Returns (clean_df, log of (step, rows_affected))."""
    missing = [c for c in REQUIRED_COLUMNS if c not in raw.columns]
    if missing:
        raise ValueError(f"Raw data is missing expected columns: {missing}")

    log: list[tuple[str, int]] = [("Raw rows", len(raw))]
    df = raw[REQUIRED_COLUMNS].copy()

    # 1. Exact duplicate rows
    n = int(df.duplicated().sum())
    df = df.drop_duplicates()
    log.append(("Removed exact duplicate rows", n))

    # 2. Types
    df["InvoiceNo"] = df["InvoiceNo"].astype(str).str.strip()
    df["StockCode"] = df["StockCode"].astype(str).str.strip().str.upper()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")
    n = int(df[["InvoiceDate", "Quantity", "UnitPrice"]].isna().any(axis=1).sum())
    df = df.dropna(subset=["InvoiceDate", "Quantity", "UnitPrice"])
    log.append(("Removed rows with unparseable date/quantity/price", n))

    # 3. Non-positive prices: adjustments, bad-debt entries, free/lost stock lines
    n = int((df["UnitPrice"] <= 0).sum())
    df = df[df["UnitPrice"] > 0]
    log.append(("Removed rows with UnitPrice <= 0 (adjustments / write-offs)", n))

    # 4. Fees, postage and manual entries
    n = int(df["StockCode"].isin(NON_PRODUCT_CODES).sum())
    df = df[~df["StockCode"].isin(NON_PRODUCT_CODES)]
    log.append(("Removed non-product lines (postage, fees, manual, samples)", n))

    # 5. Zero quantity (none expected, kept as a safeguard)
    n = int((df["Quantity"] == 0).sum())
    df = df[df["Quantity"] != 0]
    log.append(("Removed rows with Quantity == 0", n))

    # 6. Transaction type: cancelled invoices ("C" prefix) are returns.
    #    They are KEPT with negative Quantity/Revenue and flagged, so the
    #    dashboard can report gross sales and returns separately.
    is_cancel = df["InvoiceNo"].str.startswith("C")
    df["TransactionType"] = np.where(is_cancel, "Return", "Sale")
    # Consistency guard: sales must have qty > 0, returns qty < 0
    bad = ((df["TransactionType"] == "Sale") & (df["Quantity"] < 0)) | (
        (df["TransactionType"] == "Return") & (df["Quantity"] > 0))
    n = int(bad.sum())
    df = df[~bad]
    log.append(("Removed rows whose sign contradicts the invoice type", n))
    log.append(("Kept: cancelled-invoice lines flagged as Return", int((df["TransactionType"] == "Return").sum())))

    # 7. Description: standardise to the most frequent description per StockCode
    df["Description"] = df["Description"].astype("string").str.strip().str.upper()
    modal_desc = (
        df.dropna(subset=["Description"])
        .groupby("StockCode")["Description"]
        .agg(lambda s: s.value_counts().idxmax())
    )
    df["Description"] = df["StockCode"].map(modal_desc)
    n = int(df["Description"].isna().sum())
    df = df.dropna(subset=["Description"])
    log.append(("Removed rows with no description for their StockCode", n))

    # 8. CustomerID: missing IDs are kept (revenue is still real) but are
    #    excluded from customer counts. Stored as text to avoid "17850.0".
    n = int(df["CustomerID"].isna().sum())
    df["CustomerID"] = df["CustomerID"].astype("Int64").astype("string")
    log.append(("Kept: rows with missing CustomerID (excluded from customer counts)", n))

    # 9. Revenue = Quantity x UnitPrice (negative for returns)
    df["Revenue"] = (df["Quantity"] * df["UnitPrice"]).round(2)
    df["Country"] = df["Country"].astype(str).str.strip()

    df = df.sort_values("InvoiceDate").reset_index(drop=True)
    log.append(("Final rows", len(df)))
    return df, log


def main() -> None:
    raw = pd.read_excel(RAW_PATH)
    clean, log = clean_raw_data(raw)
    clean.to_csv(CLEAN_PATH, index=False)
    for step, count in log:
        print(f"{step:<75}{count:>10,}")
    print(f"\nSaved {CLEAN_PATH.relative_to(BASE_DIR)}")


if __name__ == "__main__":
    main()
