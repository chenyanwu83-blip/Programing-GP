"""A-line draft: fetch 2025 daily-max relative humidity for 18 districts.

GET from the open-meteo archive API (as required by the assignment),
parse the JSON (date list + value list, position-wise pairing), then build:
  * monthly mean of day-max RH   -> humidity_monthly.csv (18x12)
  * annual mean of day-max RH    -> humidity_annual.csv  (18 rows)

NOTE: annual means are computed from DAILY values (not by averaging the
12 monthly means) -- required statistical convention.

cache/ holds raw JSON responses for development re-checks only; the final
notebook performs the real GET requests (no hard-coded data).
"""

import json
from pathlib import Path

import pandas as pd
import requests

API_URL = "https://archive-api.open-meteo.com/v1/archive"
START_DATE, END_DATE = "2025-01-01", "2025-12-31"
DAILY_FIELD = "relative_humidity_2m_max"   # day-max RH, NOT the mean field
CACHE = Path("cache")
CACHE.mkdir(exist_ok=True)


def fetch_district_rh(name, lat, lon):
    """GET one district's 2025 daily relative_humidity_2m_max."""
    cache_file = CACHE / f"{name.replace('/', '_')}.json"
    if cache_file.exists():                    # dev-only cache, see module docstring
        return json.loads(cache_file.read_text())
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": START_DATE,
        "end_date": END_DATE,
        "daily": DAILY_FIELD,
    }
    resp = requests.get(API_URL, params=params, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    cache_file.write_text(json.dumps(data))
    return data


def parse_daily_series(data, name):
    """Pair the date list and RH list position-wise into a 365-day Series."""
    daily = data["daily"]
    dates = daily.get("time", daily.get("date"))
    values = daily[DAILY_FIELD]
    if len(dates) != 365 or len(values) != 365:
        raise ValueError(f"{name}: expected 365 days, got {len(dates)}/{len(values)}")
    missing = [d for d, v in zip(dates, values) if v is None]
    if missing:
        raise ValueError(f"{name}: missing RH values on {missing}")
    s = pd.Series(values, index=pd.to_datetime(dates), name=name, dtype="float64")
    if s.index.duplicated().any():
        raise ValueError(f"{name}: duplicated dates in API response")
    return s


def main():
    districts = pd.read_csv("../data/district.csv")
    print(f"district.csv: {len(districts)} districts")

    series = []
    for _, row in districts.iterrows():
        name, lat, lon = row["name"], row["latitude"], row["longitude"]
        data = fetch_district_rh(name, lat, lon)
        s = parse_daily_series(data, name)
        series.append(s)
        print(f"fetched {name:20s} lat={lat:<9} lon={lon:<9} "
              f"mean={s.mean():.4f}%  range={s.min():.0f}-{s.max():.0f}")

    year = pd.concat(series, axis=1)
    if year.shape != (365, 18):
        raise ValueError(f"unexpected full-year shape {year.shape}")

    # monthly means (long format: name, month, mean_day_max_rh)
    # NB: read each district's own column from `year` -- a stale loop variable
    # here once made all 18 districts share the last district's monthly values.
    monthly = pd.DataFrame(
        [(name, month, year.loc[year.index.month == month, name].mean())
         for name in year.columns for month in range(1, 13)],
        columns=["name", "month", "mean_day_max_rh"],
    )
    monthly.to_csv("humidity_monthly.csv", index=False)

    # annual means straight from the 365 daily values
    annual = pd.DataFrame({"annual_mean_day_max_rh": year.mean()}).reset_index().rename(columns={"index": "name"})
    annual = annual.merge(districts, on="name")[["name", "latitude", "longitude", "annual_mean_day_max_rh"]]
    annual.to_csv("humidity_annual.csv", index=False)

    print(f"\nsaved humidity_monthly.csv ({len(monthly)} rows) and humidity_annual.csv ({len(annual)} rows)")
    print("\nannual mean day-max RH preview:")
    print(annual.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
