"""Assemble the final single-file case_study.ipynb from verified logic.

Run from case_study/.  The notebook is written to the project root
(assigtnment3/) so that its relative paths are data/district.csv,
data/station.csv and data/aqi/, as agreed in the team plan.
"""

from pathlib import Path

import nbformat as nbf

nb = nbf.v4.new_notebook()
nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nb.metadata["language_info"] = {"name": "python"}

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s))
code = lambda s: cells.append(nbf.v4.new_code_cell(s))

md("""# CDS532 Case Study: Air Pollution in Hong Kong (2025)

Group submission.  Run this notebook top-to-bottom from the project root
(the folder that contains `data/`).  It performs real GET requests to the
open-meteo archive API.

# Student Name: Type your name here
# Student ID: Type your student ID here""")

code("""# 1. Imports and configuration
from pathlib import Path

import folium
import matplotlib.pyplot as plt
import pandas as pd
import requests

YEAR = 2025
API_URL = "https://archive-api.open-meteo.com/v1/archive"
START_DATE, END_DATE = f"{YEAR}-01-01", f"{YEAR}-12-31"
DAILY_FIELD = "relative_humidity_2m_max"   # day-max RH (not the mean field)

# policy for '-' / '-*' AQHI values (not defined in the assignment text;
# pending teacher confirmation).  "zero" = treat as missing -> fill 0.
# "skip" = exclude that day from that station's mean.
DASH_POLICY = 'zero'""")

code("""# 2. Read the 18 district and 18 station coordinates
districts = pd.read_csv("data/district.csv")
stations = pd.read_csv("data/station.csv")
assert len(districts) == 18 and len(stations) == 18
districts, stations""")

code("""# 3. Fetch 2025 daily-max relative humidity for all 18 districts (GET)
def fetch_daily_rh(name, lat, lon):
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": START_DATE,
        "end_date": END_DATE,
        "daily": DAILY_FIELD,
    }
    resp = requests.get(API_URL, params=params, timeout=60)
    resp.raise_for_status()
    return resp.json()

def parse_daily_rh(data, name):
    dates = data["daily"]["time"]
    values = data["daily"][DAILY_FIELD]
    assert len(dates) == 365 and len(values) == 365, f"{name}: expected 365 days"
    assert all(v is not None for v in values), f"{name}: missing RH values"
    return pd.Series(values, index=pd.to_datetime(dates), name=name, dtype="float64")

rh_by_district = [
    parse_daily_rh(fetch_daily_rh(r["name"], r["latitude"], r["longitude"]), r["name"])
    for _, r in districts.iterrows()
]
rh_year = pd.concat(rh_by_district, axis=1)
assert rh_year.shape == (365, 18)
rh_year.iloc[:3, :4]""")

code("""# 4. Phase 1: monthly mean day-max RH, 18 districts (3x4 bar charts)
MONTH_NAMES = ["January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November", "December"]

fig, axes = plt.subplots(3, 4, figsize=(20, 12))
for i, ax in enumerate(axes.flat):
    month_data = rh_year[rh_year.index.month == i + 1]
    ax.bar(districts["name"], month_data.mean(), color="tab:blue")
    ax.set_title(MONTH_NAMES[i])
    ax.set_ylim(0, 100)
    ax.tick_params(axis="x", rotation=90, labelsize=7)
fig.suptitle("Monthly Mean Day-Max Relative Humidity of 18 Districts in Hong Kong (2025)")
fig.tight_layout()
plt.show()""")

code("""# 5. Annual mean day-max RH per district (from the 365 daily values,
#    NOT an average of the 12 monthly means)
humidity_annual = pd.DataFrame({"annual_mean_day_max_rh": rh_year.mean()}) \\
    .reset_index(names="name") \\
    .merge(districts, on="name")[["name", "latitude", "longitude", "annual_mean_day_max_rh"]]
humidity_annual""")

code("""# 6. AQHI: read 12 monthly files, clean, keep the Daily Max rows
def clean_aqhi_value(raw, dash_policy=DASH_POLICY):
    s = str(raw).strip()
    if pd.isna(raw) or s == "":
        return 0.0              # missing -> 0 (read_csv empty cells come in as NaN)
    core = s.replace("*", "").replace("+", "").strip()
    if core == "":
        return 0.0                                  # decoration only -> empty -> 0
    try:
        return float(core)
    except ValueError:
        if core == "-":
            return 0.0 if dash_policy == "zero" else float("nan")
        raise ValueError(f"unrecognized AQHI value: {raw!r}")

def load_month_daily_max(path):
    df = pd.read_csv(path, encoding="utf-8-sig")
    date_col, hour_col = df.columns[0], df.columns[1]
    df[date_col] = df[date_col].ffill()             # empty Date = same day as above
    daily = df[df[hour_col].astype(str).str.strip() == "Daily Max"].copy()
    assert not daily.empty, f"no Daily Max rows in {path}"
    daily = daily.set_index(date_col).drop(columns=[hour_col])
    return daily.map(clean_aqhi_value)

aqhi_year = pd.concat([
    load_month_daily_max(f"data/aqi/{YEAR}{m:02d}_Eng.csv") for m in range(1, 13)
])
assert aqhi_year.shape == (365, 18) and not aqhi_year.index.duplicated().any()
aqhi_year.iloc[:3, :4]""")

code("""# 7. Annual mean day-max AQHI per station, joined to station.csv by NAME
aqhi_annual = pd.DataFrame({"annual_mean_day_max_aqhi": aqhi_year.mean()}) \\
    .reset_index(names="name") \\
    .merge(stations, on="name")[["name", "latitude", "longitude", "annual_mean_day_max_aqhi"]]
aqhi_annual""")

code("""# 8. Phase 2: interactive map -- 18 blue district markers + 18 red station markers
map_hk = folium.Map(location=[22.32, 114.17], zoom_start=10)

for _, r in districts.merge(humidity_annual, on="name", suffixes=("", "_hum")).iterrows():
    folium.Marker(
        location=[r["latitude"], r["longitude"]],
        popup=f"{r['name']}\\nAnnual Average Relative Humidity: {r['annual_mean_day_max_rh']}",
        icon=folium.Icon(color="blue"),
    ).add_to(map_hk)

for _, r in stations.merge(aqhi_annual, on="name", suffixes=("", "_aqhi")).iterrows():
    folium.Marker(
        location=[r["latitude"], r["longitude"]],
        popup=f"{r['name']}\\nAnnual Average AQHI: {r['annual_mean_day_max_aqhi']}",
        icon=folium.Icon(color="red"),
    ).add_to(map_hk)

map_hk.save("case_study_map.html")
map_hk""")

nb.cells = cells
nbf.validate(nb)
out = Path("../case_study.ipynb").resolve()
nbf.write(nb, out)
print(f"written {out} with {len(cells)} cells")
