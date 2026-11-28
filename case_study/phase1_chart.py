"""Phase 1 bar chart: monthly mean day-max RH of 18 districts (3x4 subplots)."""

import matplotlib.pyplot as plt
import pandas as pd

MONTH_NAMES = ["January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November", "December"]


def plot_phase1(monthly_csv="humidity_monthly.csv", out_png="phase1_humidity.png"):
    monthly = pd.read_csv(monthly_csv)
    districts = monthly["name"].unique()          # keep district.csv order

    fig, axes = plt.subplots(3, 4, figsize=(20, 12))
    for i, ax in enumerate(axes.flat):
        month = i + 1
        sub = monthly[monthly["month"] == month].set_index("name").loc[districts]
        ax.bar(districts, sub["mean_day_max_rh"], color="tab:blue")
        ax.set_title(MONTH_NAMES[i])
        ax.set_ylim(0, 100)
        ax.tick_params(axis="x", rotation=90, labelsize=7)
    fig.suptitle("Monthly Mean Day-Max Relative Humidity of 18 Districts in Hong Kong (2025)")
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    print(f"saved {out_png}")
    return fig


if __name__ == "__main__":
    plot_phase1()
