"""Part C: Backtest at origins 94, 113, and 134, MAPE tables, and accuracy band."""

import numpy as np
import pandas as pd

from forecast import load_data, make_forecast


def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100


def run_backtest(origins=(94, 113, 134), out_path="outputs/backtest.csv"):
    """C1: Run make_forecast at each origin and attach actuals, baseline, and APE."""
    weekly, _, cal = load_data()
    actuals = weekly[["sku_id", "week_no", "weekly_units", "is_festive_week", "category"]]

    frames = []
    for origin in origins:
        fcst = make_forecast(origin, weekly, cal)
        fcst["origin"] = origin
        merged = fcst.merge(actuals, on=["sku_id", "week_no"], how="left")
        merged = merged.rename(columns={"weekly_units": "actual_units"})
        merged["no_uplift_forecast"] = merged["baseline_units"]
        merged["ape_model"] = ape(merged["actual_units"], merged["forecast_units"])
        merged["ape_no_uplift"] = ape(merged["actual_units"], merged["no_uplift_forecast"])
        frames.append(merged)

    bt = pd.concat(frames, ignore_index=True)
    bt.to_csv(out_path, index=False)
    print(f"Saved {out_path} ({len(bt)} rows)")
    return bt


def report_mape(bt):
    """C2: Print MAPE overall, festive vs. non-festive, and by category."""
    print("\n=== C2: MAPE Overall (%) ===")
    overall = pd.DataFrame({
        "model_mape": [bt["ape_model"].mean()],
        "no_uplift_mape": [bt["ape_no_uplift"].mean()],
    }).round(2)
    print(overall.to_string(index=False))

    print("\n=== C2: MAPE Festive vs. Non-Festive (%) ===")
    fest_tbl = (
        bt.groupby("is_festive_week")[["ape_model", "ape_no_uplift"]]
        .mean()
        .round(2)
        .rename(index={0: "Non-festive (0)", 1: "Festive (1)"})
    )
    print(fest_tbl.to_string())

    print("\n=== C2: MAPE by Category (%) ===")
    cat_tbl = bt.groupby("category")[["ape_model", "ape_no_uplift"]].mean().round(2)
    print(cat_tbl.to_string())


def compute_accuracy_band(bt, fcst_path="outputs/forecast_next4w.csv"):
    """C3: Compute relative error stats, check empirical rule, and add band to forecast_next4w.csv."""
    e = (bt["actual_units"] - bt["forecast_units"]) / bt["forecast_units"]
    mu = float(e.mean())
    s = float(e.std(ddof=1))

    within_1s = float(((e >= mu - s) & (e <= mu + s)).mean() * 100)
    within_2s = float(((e >= mu - 2 * s) & (e <= mu + 2 * s)).mean() * 100)

    lower_mult = 1.0 + mu - 1.96 * s
    upper_mult = 1.0 + mu + 1.96 * s

    bt_lower = bt["forecast_units"] * lower_mult
    bt_upper = bt["forecast_units"] * upper_mult
    inside_band = float(((bt["actual_units"] >= bt_lower) & (bt["actual_units"] <= bt_upper)).mean() * 100)

    print("\n=== C3: Accuracy Band Statistics ===")
    print(f"Mean relative error (mu): {mu:.4f}")
    print(f"Std dev relative error (s): {s:.4f}")
    print(f"Share within mu +/- 1s: {within_1s:.2f}% (empirical rule: 68%)")
    print(f"Share within mu +/- 2s: {within_2s:.2f}% (empirical rule: 95%)")
    print(f"Band multipliers: lower = {lower_mult:.4f}, upper = {upper_mult:.4f}")
    print(f"Share of backtest actuals inside band: {inside_band:.2f}%")

    fcst = pd.read_csv(fcst_path)
    fcst["lower_units"] = (fcst["forecast_units"] * lower_mult).round(4)
    fcst["upper_units"] = (fcst["forecast_units"] * upper_mult).round(4)
    fcst.to_csv(fcst_path, index=False)
    print(f"\nUpdated {fcst_path} with lower_units and upper_units")


def main():
    """Run full Part C backtest, MAPE reporting, and accuracy band update."""
    bt = run_backtest()
    report_mape(bt)
    compute_accuracy_band(bt)


if __name__ == "__main__":
    main()