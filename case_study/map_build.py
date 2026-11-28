"""Phase 2 interactive map: 18 blue district markers + 18 red station markers.

Blue (districts, district.csv): popup = annual mean day-max relative humidity.
Red (stations, station.csv):    popup = annual mean day-max AQHI.
Marker positions are joined by NAME to the coordinate files (never by row
number), matching the assignment requirement.
"""

import folium
import pandas as pd


def build_map(humidity_csv="humidity_annual.csv", aqhi_csv="aqhi_annual.csv",
              out_html="case_study_map.html"):
    districts = pd.read_csv("../data/district.csv")
    stations = pd.read_csv("../data/station.csv")
    hum = pd.read_csv(humidity_csv)
    aqhi = pd.read_csv(aqhi_csv)

    # sanity: name joins must be exact and complete
    assert set(hum["name"]) == set(districts["name"]), "district names mismatch"
    assert set(aqhi["name"]) == set(stations["name"]), "station names mismatch"

    m = folium.Map(location=[22.32, 114.17], zoom_start=10)

    for _, r in districts.merge(hum, on="name").iterrows():
        folium.Marker(
            location=[r["latitude_x"], r["longitude_x"]],
            popup=f"{r['name']}\nAnnual Average Relative Humidity: {r['annual_mean_day_max_rh']}",
            icon=folium.Icon(color="blue"),
        ).add_to(m)

    for _, r in stations.merge(aqhi, on="name").iterrows():
        folium.Marker(
            location=[r["latitude_x"], r["longitude_x"]],
            popup=f"{r['name']}\nAnnual Average AQHI: {r['annual_mean_day_max_aqhi']}",
            icon=folium.Icon(color="red"),
        ).add_to(m)

    m.save(out_html)
    print(f"saved {out_html} (18 blue district markers + 18 red station markers)")
    return m


if __name__ == "__main__":
    build_map()
