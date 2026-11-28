"""Independent recalculation of station annual means (cross-check, B7 spirit).

Deliberately uses ONLY the csv module + plain Python (no pandas, no
aqhi_processing) so that a shared bug cannot hide.  Compares against
aqhi_annual.csv produced by the pandas pipeline.
"""

import csv
from pathlib import Path

DATA = Path("../data")
DASH_POLICY = "zero"  # must mirror aqhi_processing.DASH_POLICY


def clean(raw):
    s = str(raw).strip()
    if s == "":
        return 0.0
    core = s.replace("*", "").replace("+", "").strip()
    if core == "":
        return 0.0
    try:
        return float(core)
    except ValueError:
        if core == "-":
            return 0.0 if DASH_POLICY == "zero" else None
        raise


# ---- independent computation -------------------------------------------------
sums = {}   # station -> [sum, n]
days = 0
for m in range(1, 13):
    with open(DATA / "aqi" / f"2025{m:02d}_Eng.csv", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        header = [c.strip() for c in next(reader)]
        stations = header[2:]
        for row in reader:
            if row[1].strip() != "Daily Max":
                continue
            days += 1
            for name, raw in zip(stations, row[2:]):
                v = clean(raw)
                if v is None:
                    continue
                s = sums.setdefault(name, [0.0, 0])
                s[0] += v
                s[1] += 1

# ---- compare with pipeline output --------------------------------------------
pipeline = {}
with open("aqhi_annual.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        pipeline[r["name"]] = float(r["annual_mean_day_max_aqhi"])

fail = 0
for name in stations:
    total, n = sums[name]
    mine = total / n
    theirs = pipeline[name]
    ok = abs(mine - theirs) < 1e-12 and n == 365
    if not ok:
        fail += 1
    print(f"[{'PASS' if ok else 'FAIL'}] {name:15s} independent={mine:.13f}  pipeline={theirs:.13f}  n={n}")

print(f"\ndaily rows seen: {days} (expect 365)")

# ---- anchor against the assignment PDF sample popup --------------------------
sha_tin = sums["Sha Tin"][0] / sums["Sha Tin"][1]
pdf_sample = 4.1068493150684935
print(f"Sha Tin vs assignment PDF popup sample: {sha_tin!r} == {pdf_sample!r} -> {sha_tin == pdf_sample}")

# ---- targeted cell checks (decorated / empty / dash values) ------------------
print("\ncell-level spot checks:")
cases = [("*", 0.0), ("5*", 5.0), ("6+", 6.0), ("", 0.0), ("-", 0.0)]
for raw, expect in cases:
    got = clean(raw)
    print(f"[{'PASS' if got == expect else 'FAIL'}] clean({raw!r}) == {expect}")

print("\nRESULT:", "ALL PASS" if fail == 0 and days == 365 and sha_tin == pdf_sample else "MISMATCH FOUND")
