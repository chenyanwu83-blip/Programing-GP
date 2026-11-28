"""B2: single-month cleaning prototype + one clickable folium marker.

Run from case_study/.  Produces prototype_map.html.
"""

import pandas as pd
import folium

from aqhi_processing import load_month_daily_max, clean_aqhi_value, DASH_POLICY

# --- single month (January) cleaning demo ---------------------------------
jan = load_month_daily_max("../data/aqi/202501_Eng.csv")
print(f"January shape: {jan.shape} (expect 31 rows x 18 stations)")
print(f"date range   : {jan.index[0]} -> {jan.index[-1]}")
print(f"Jan means    :\n{jan.mean().round(3)}")

# spot-check known decorated values, e.g. '5*' on 2025-01-02 Tuen Mun? use raw csv
raw = pd.read_csv("../data/aqi/202501_Eng.csv", encoding="utf-8-sig")
decorated = raw[raw.apply(lambda r: any("*" in str(v) or "+" in str(v) for v in r[2:]), axis=1)]
print(f"\nrows containing * or + in January: {len(decorated)} (cleaned above)")

# --- one clickable red station marker (prototype) --------------------------
station = pd.read_csv("../data/station.csv")
name, lat, lon = station.iloc[0][["name", "latitude", "longitude"]]
mean_val = jan[name].mean()

m = folium.Map(location=[22.32, 114.17], zoom_start=10)
folium.Marker(
    location=[lat, lon],
    popup=f"{name}\nJanuary Mean Day-Max AQHI: {mean_val}",
    icon=folium.Icon(color="red"),
).add_to(m)
m.save("prototype_map.html")
print(f"\nprototype_map.html written: marker {name} @ ({lat}, {lon}), Jan mean = {mean_val}")
print(f"DASH_POLICY in effect: {DASH_POLICY}")
