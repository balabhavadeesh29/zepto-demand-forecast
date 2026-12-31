"""Part B: Festive-uplift forecasting model (R2, R4, R5)."""

import pandas as pd


def load_data(weekly_path="data/weekly_demand.csv", sku_path="data/sku_master.csv", cal_path="data/calendar.csv"):
    """Load weekly demand, SKU master, and calendar tables."""
    weekly = pd.read_csv(weekly_path)
    sku = pd.read_csv(sku_path)
    cal = pd.read_csv(cal_path)
    weekly = weekly.merge(sku[["sku_id", "category"]], on="sku_id", how="left")
    return weekly, sku, cal


def baseline(weekly_df, target_week):
    """R2: Mean weekly_units of non-festive weeks in [target_week - 12, target_week - 1].

    A SKU qualifies only if it has at least 4 such non-festive weeks; otherwise
    it is excluded as a cold-start SKU.
    """
    window = weekly_df[
        (weekly_df["week_no"] >= target_week - 12)
        & (weekly_df["week_no"] <= target_week - 1)
        & (weekly_df["is_festive_week"] == 0)
    ]
    stats = window.groupby("sku_id")["weekly_units"].agg(["count", "mean"])
    qualifying = stats[stats["count"] >= 4]["mean"]
    return qualifying


def festive_multipliers(weekly_df, origin):
    """R3 & R4: Mean festive ratio per (category, festival_label) using only week_no <= origin."""
    fest = weekly_df[
        (weekly_df["is_festive_week"] == 1)
        & (weekly_df["week_no"] <= origin)
        & (weekly_df["festival_label"].notna())
    ].copy()

    ratios = []
    for wk in sorted(fest["week_no"].unique()):
        base = baseline(weekly_df, wk)
        sub = fest[fest["week_no"] == wk].copy()
        sub["base_units"] = sub["sku_id"].map(base)
        sub = sub.dropna(subset=["base_units"])
        sub["ratio"] = sub["weekly_units"] / sub["base_units"]
        ratios.append(sub[["category", "festival_label", "ratio"]])

    if not ratios:
        return pd.Series(dtype=float)

    all_ratios = pd.concat(ratios, ignore_index=True)
    return all_ratios.groupby(["category", "festival_label"])["ratio"].mean()


def make_forecast(origin, weekly_df=None, cal_df=None):
    """R5: Forecast weeks origin + 1 to origin + 4 for all qualifying SKUs.

    Uses only weeks <= origin. Returns a DataFrame with:
    sku_id, week_no, week_start, festival_label, baseline_units,
    multiplier, forecast_units, price_inr, value_inr.
    """
    if weekly_df is None or cal_df is None:
        weekly_df, _, cal_df = load_data()

    hist = weekly_df[weekly_df["week_no"] <= origin]
    base = baseline(hist, origin + 1)
    mult = festive_multipliers(hist, origin)

    sku_info = (
        hist.sort_values("week_no")
        .groupby("sku_id")
        .agg(category=("category", "last"), price_inr=("price_inr", "last"))
    )

    future_weeks = (
        cal_df[(cal_df["week_no"] >= origin + 1) & (cal_df["week_no"] <= origin + 4)][
            ["week_no", "week_start", "festival_label", "is_festive_week"]
        ]
        .drop_duplicates()
        .sort_values("week_no")
    )

    rows = []
    for sku_id, base_units in base.items():
        cat = sku_info.loc[sku_id, "category"]
        price = sku_info.loc[sku_id, "price_inr"]
        for _, fw in future_weeks.iterrows():
            lab = fw["festival_label"] if pd.notna(fw["festival_label"]) else ""
            if lab and (cat, lab) in mult.index:
                m = float(mult.loc[(cat, lab)])
            else:
                m = 1.0
            fcst = float(base_units * m)
            rows.append({
                "sku_id": sku_id,
                "week_no": int(fw["week_no"]),
                "week_start": fw["week_start"],
                "festival_label": lab,
                "baseline_units": round(float(base_units), 4),
                "multiplier": round(m, 4),
                "forecast_units": round(fcst, 4),
                "price_inr": int(price),
                "value_inr": round(fcst * price, 2),
            })

    return pd.DataFrame(rows)


def main():
    """Run forecast at origin 144, save outputs/forecast_next4w.csv, and print summary."""
    weekly, sku, cal = load_data()
    fcst = make_forecast(144, weekly, cal)
    fcst.to_csv("outputs/forecast_next4w.csv", index=False)

    all_skus = set(sku["sku_id"])
    cold_start = sorted(all_skus - set(fcst["sku_id"]))

    print(f"Saved outputs/forecast_next4w.csv ({len(fcst)} rows)")
    print("\nCluster forecast per week:")
    summary = fcst.groupby(["week_no", "week_start", "festival_label"], dropna=False).agg(
        total_units=("forecast_units", "sum"),
        total_inr=("value_inr", "sum"),
    ).reset_index()
    print(summary.to_string(index=False))
    print(f"\n4-week total: {fcst['forecast_units'].sum():,.2f} units | INR {fcst['value_inr'].sum():,.2f}")
    print(f"Cold-start SKUs excluded ({len(cold_start)}): {', '.join(cold_start)}")


if __name__ == "__main__":
    main()