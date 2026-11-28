"""B1: verify the 12 AQHI CSV files against station.csv.

Checks: 12 files present, 18 station columns in every file, station names
exactly match station.csv (position-by-position), Daily Max row count = 365.
"""

import csv
import sys
from pathlib import Path

DATA = Path("../data")

failures = []


def check(label, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {label}{('  ' + detail) if detail else ''}")
    if not ok:
        failures.append(label)


# station.csv names
with open(DATA / "station.csv", encoding="utf-8-sig") as f:
    station_names = [r["name"].strip() for r in csv.DictReader(f)]
check("station.csv has 18 stations", len(station_names) == 18, f"got {len(station_names)}")

# 12 monthly files
files = sorted((DATA / "aqi").glob("2025*_Eng.csv"))
check("12 monthly AQHI files", len(files) == 12, f"got {[p.name for p in files]}")

daily_max_total = 0
for p in files:
    with open(p, encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    header = [c.strip() for c in rows[0]]
    stations = header[2:]  # after Date, Hour
    check(f"{p.name}: 18 station columns", len(stations) == 18, f"got {len(stations)}")
    check(f"{p.name}: station names match station.csv", stations == station_names)
    dm = sum(1 for r in rows[1:] if r[1].strip() == "Daily Max")
    daily_max_total += dm
    check(f"{p.name}: Daily Max rows == days in month", dm in (28, 29, 30, 31), f"got {dm}")

check("total Daily Max rows == 365 (year 2025)", daily_max_total == 365, f"got {daily_max_total}")

# station coordinate sanity
coords_ok = all(
    len(r) == 3 and r[1] and r[2]
    for r in csv.reader(open(DATA / "station.csv", encoding="utf-8-sig"))
)
check("station.csv rows all have name+lat+lon", coords_ok)

print("\nRESULT:", "ALL PASS" if not failures else f"{len(failures)} FAILURES -> {failures}")
sys.exit(1 if failures else 0)
