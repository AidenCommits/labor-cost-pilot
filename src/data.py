"""data.py - load the synthetic data with the right types and a few derived columns."""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
OT_AFTER = 40
TIRED_HOURS = 32
NEW_DAYS = 90
LABOR = ["Wages", "Employer payroll taxes", "Temp agency labor"]


def people():
    return pd.read_csv(DATA / "people.csv", parse_dates=["hired", "left"])


def time_entries():
    t = pd.read_csv(DATA / "time_entries.csv", parse_dates=["date"]).merge(people()[["person", "role", "wage"]])
    t["week"] = t["date"] - pd.to_timedelta(t["date"].dt.weekday, unit="D")
    return t


def weekly_hours():
    """One row per person-week: hours, overtime (past 40) and regular hours."""
    wk = time_entries().groupby(["person", "role", "wage", "week"], as_index=False)["hours"].sum()
    wk["ot"] = (wk["hours"] - OT_AFTER).clip(lower=0)
    wk["regular"] = wk["hours"] - wk["ot"]
    return wk


def agency_hours():
    return pd.read_csv(DATA / "agency_hours.csv", parse_dates=["week"])


def ledger():
    return pd.read_csv(DATA / "ledger.csv", parse_dates=["date"])


def revenue():
    return pd.read_csv(DATA / "revenue.csv", parse_dates=["week_ending"])


def job_days():
    """Job-days with the crew conditions the breakage analysis tests."""
    j = pd.read_csv(DATA / "job_days.csv", parse_dates=["date"])
    j["breakage"] = j["breakage_events"] > 0
    j["move_back"] = j["stage"].eq("move_back")
    j["thu_fri"] = j["weekday"].isin(["Thu", "Fri"])
    j["tired"] = j["max_hours_before"] >= TIRED_HOURS
    j["short_crew"] = j["crew_size"] < j["planned_size"]
    return j
