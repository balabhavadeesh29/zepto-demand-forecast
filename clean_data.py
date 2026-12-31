"""Part A1: Clean raw daily sales data according to the brief's 5 rules."""

import numpy as np
import pandas as pd


def print_stats(df, label):
    """Print row count and distinct sku_id count for a DataFrame."""
    print(f"{label}: {len(df):,} rows | {df['sku_id'].nunique()} distinct sku_id values")


def clean_sales_data(input_path="data/raw_daily_sales.csv", output_path="data/clean_daily_sales.csv"):
    """Load raw daily sales, apply cleaning rules 1-5 in order, and save clean CSV."""
    df = pd.read_csv(input_path)
    print_stats(df, "Before Rule 1 (raw)")

    # Rule 1: Drop exact duplicate rows
    df = df.drop_duplicates().copy()
    print_stats(df, "After Rule 1 (drop exact duplicates)")

    # Rule 2: Strip spaces from sku_id and make it uppercase
    df["sku_id"] = df["sku_id"].astype(str).str.strip().str.upper()
    print_stats(df, "After Rule 2 (strip & uppercase sku_id)")

    # Rule 3: Convert selling_price text to integer price_inr
    df["price_inr"] = (
        df["selling_price"]
        .astype(str)
        .str.replace(r"[^\d]", "", regex=True)
        .astype(int)
    )
    print_stats(df, "After Rule 3 (convert selling_price to price_inr)")

    # Rule 4: Set units_sold above 1,000 to blank (NaN)
    error_mask = df["units_sold"] > 1000
    n_blanked = int(error_mask.sum())
    df.loc[error_mask, "units_sold"] = np.nan
    print(f"Rule 4 blanked {n_blanked} entry-error values (> 1,000)")
    print_stats(df, "After Rule 4 (blank units_sold > 1,000)")

    # Rule 5: Leave every other blank units_sold as blank (NaN)
    total_blanks = int(df["units_sold"].isna().sum())
    print(f"After Rule 5 (leave blanks as NaN): {total_blanks} total blank units_sold values")
    print_stats(df, "Final clean dataset")

    out = df[["sale_date", "sku_id", "units_sold", "price_inr"]]
    out.to_csv(output_path, index=False)
    print(f"Saved {output_path}")


if __name__ == "__main__":
    clean_sales_data()