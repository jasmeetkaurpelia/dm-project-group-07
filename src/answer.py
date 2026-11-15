"""
answer.py — answer to the problem statement (report section 8)

How do the calendar and the weather change daily bike traffic?
Uses the cleaned model table; outage days and missing days are left out.
Writes docs/monthly_bikes.png (the chart in the report).

Run from the repo root, after cleaning.py:
    python src/answer.py
The per-site version (median of 29 sites, R² 0.57) is in notebooks/effect_analysis.ipynb.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
m = pd.read_csv(ROOT / "data" / "processed" / "2025" / "model_table.csv", parse_dates=["date"])
valid = m[~m["is_missing"] & ~m["is_outage"] & m["bikes_total"].notna()]
print(f"Valid site-days: {len(valid):,}\n")

print(f"{'Condition':28}{'With':>8}{'Without':>9}{'Change':>8}  Days")
for name, mask in [("Public holiday", valid["is_holiday"]),
                   ("Weekend", valid["is_weekend"]),
                   ("Rainy day (>= 1 mm)", valid["is_rainy"])]:
    with_, without = valid.loc[mask, "bikes_total"].mean(), valid.loc[~mask, "bikes_total"].mean()
    days = valid.loc[mask, "date"].nunique()
    print(f"{name:28}{with_:>8,.0f}{without:>9,.0f}{(with_ / without - 1) * 100:>7.0f} %  {days}")

# Temperature: per site-day (busy and quiet counters mixed) vs daily total of full-year counters
print(f"\nCorrelation temperature ~ bikes, per site-day: {valid['bikes_total'].corr(valid['temp_mean_c']):.2f}")
full_year = m.groupby("site_id").apply(lambda g: not (g["is_missing"] | g["is_outage"]).any())
daily = (valid[valid["site_id"].isin(full_year[full_year].index)]
         .groupby("date").agg(total=("bikes_total", "sum"), temp=("temp_mean_c", "first")))
print(f"Correlation temperature ~ daily total, {full_year.sum()} full-year counters: "
      f"{daily['total'].corr(daily['temp']):.2f}")

# Chart: mean bikes per counter per day, by month
monthly = valid.groupby(valid["date"].dt.month)["bikes_total"].mean()
labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
top = monthly.idxmax()
fig, ax = plt.subplots(figsize=(13.4, 5.4), dpi=150)
bars = ax.bar(labels, monthly.values, color=["#2a78d6" if mo == top else "#c4c4b8" for mo in monthly.index], width=0.62)
for bar, mo, val in zip(bars, monthly.index, monthly.values):
    ax.text(bar.get_x() + bar.get_width() / 2, val + 40, f"{val:,.0f}", ha="center", fontsize=12,
            weight="bold" if mo in (top, monthly.idxmin()) else "normal", color="#222" if mo == top else "#555")
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.set_yticks([])
ax.tick_params(axis="x", labelsize=13, length=0)
full = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
fig.text(0.03, 0.95, f"Bike traffic in {full[top - 1]} is about two thirds higher than in {full[monthly.idxmin() - 1]}",
         fontsize=17, weight="bold")
fig.text(0.03, 0.885, "Mean bikes per counter per day, Heidelberg + Mannheim, 2025 (outage and missing days left out)",
         fontsize=12.5, color="#555")
fig.subplots_adjust(top=0.8, bottom=0.08, left=0.03, right=0.98)
fig.savefig(ROOT / "docs" / "monthly_bikes.png", facecolor="white")
print("\nWritten: docs/monthly_bikes.png")