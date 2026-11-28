"""B3+B4: full-year daily-max AQHI and annual mean per station.

Produces the B -> A handoff table (agreed schema):
    name, latitude, longitude, annual_mean_day_max_aqhi
Saved to aqhi_annual.csv for A's cross-checking and the final notebook.
"""

import pandas as pd

from aqhi_processing import load_year_daily_max, annual_mean_per_station, DASH_POLICY

year = load_year_daily_max()
print(f"full-year shape: {year.shape} (expect 365 x 18)")
print(f"date range     : {year.index[0]} -> {year.index[-1]}")
n_nan = int(year.isna().sum().sum())
print(f"NaN cells      : {n_nan} "
      f"({'none under DASH_POLICY=zero, as expected' if n_nan == 0 else 'from skip policy'})")

means = annual_mean_per_station(year)

stations = pd.read_csv("../data/station.csv").set_index("name")
handoff = pd.DataFrame({
    "annual_mean_day_max_aqhi": means,
}).join(stations[["latitude", "longitude"]]).reset_index().rename(columns={"index": "name"})
handoff = handoff[["name", "latitude", "longitude", "annual_mean_day_max_aqhi"]]

handoff.to_csv("aqhi_annual.csv", index=False)
print(f"\nhandoff table (18 rows) saved to aqhi_annual.csv:\n{handoff.round(4).to_string(index=False)}")
