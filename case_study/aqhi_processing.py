"""AQHI data loading, cleaning and annual statistics.

Member B's work line for the CDS532 case study:
    read 12 monthly AQHI CSV files -> clean -> keep Daily Max rows
    -> annual mean per station.

Cleaning rules (from the assignment PDF):
    * remove the extra symbols "+" and "*";
    * empty values -> fill with 0 (except Date / Hour columns, which we
      do not touch: empty Date cells just mean "same day as above").

Undefined case ("-" / "-*" values, found in the real data but not
covered by the assignment text):
    controlled by DASH_POLICY below -- pending teacher confirmation.
"""

import pandas as pd

# Policy switch for "-" / "-*" values (asked the teacher; change here only).
#   "zero" -> treat as missing, fill with 0 (same rule as empty values)
#   "skip" -> treat as invalid for that day, exclude from that station's mean
DASH_POLICY = "zero"

DATA_DIR = "../data/aqi"


def clean_aqhi_value(raw, dash_policy=DASH_POLICY):
    """Clean one AQHI cell: strip '+'/'*', return float.

    Empty -> 0.0 (assignment rule).  '-'/'-*' -> per DASH_POLICY.
    """
    s = str(raw).strip()
    if pd.isna(raw) or s == "":  # read_csv turns empty cells into NaN -> fill 0
        return 0.0  # assignment rule: missing values fill with zero
    core = s.replace("*", "").replace("+", "").strip()
    if core == "":
        return 0.0  # decoration only (e.g. "*") -> empty after stripping -> 0
    try:
        return float(core)
    except ValueError:
        if core == "-":
            return 0.0 if dash_policy == "zero" else float("nan")
        raise ValueError(f"unrecognized AQHI value: {raw!r}")


def load_month_daily_max(csv_path):
    """Return one month as a DataFrame: index = date (str), columns = stations."""
    df = pd.read_csv(csv_path, encoding="utf-8-sig")
    date_col, hour_col = df.columns[0], df.columns[1]
    df[date_col] = df[date_col].ffill()          # empty Date = same day as above
    daily = df[df[hour_col].astype(str).str.strip() == "Daily Max"].copy()
    if daily.empty:
        raise ValueError(f"no Daily Max rows found in {csv_path}")
    daily[date_col] = daily[date_col].astype(str).str.strip()
    daily = daily.set_index(date_col)
    daily = daily.drop(columns=[hour_col])
    return daily.map(clean_aqhi_value)


def load_year_daily_max(data_dir=DATA_DIR, months=range(1, 13)):
    """Concatenate the 12 monthly files into one 365-row DataFrame."""
    frames = []
    for m in months:
        path = f"{data_dir}/2025{m:02d}_Eng.csv"
        frames.append(load_month_daily_max(path))
    year = pd.concat(frames)
    if year.index.duplicated().any():
        dup = year.index[year.index.duplicated()].tolist()
        raise ValueError(f"duplicated dates after merge: {dup}")
    return year


def annual_mean_per_station(year_df):
    """Annual mean of daily-max AQHI for each station (a Series, 18 values)."""
    return year_df.mean(axis=0)
