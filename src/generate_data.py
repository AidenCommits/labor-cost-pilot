"""
generate_data.py - build the synthetic company behind this project.

Every number in this project comes from here. The company, its people, vendors and
figures are all invented. The data has the same shape as a real restoration
company's QuickBooks exports and job app (spending ledger, time entries, agency
hours, job-days with crews, breakage events), and it is built so the same kinds
of patterns can appear: steady overtime, agency labor covering a staffing gap,
fast turnover among new hires, and breakage concentrated on late-week move-backs.
Those patterns come from the rules below, not from copying any real records.

A fixed seed means everyone who runs this gets the same files.

Run from the project root:
    python src/generate_data.py
"""
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 2      # a typical draw: across seeds 1-30 the late-week move-back pattern reaches p < 0.05 in 26 of 30
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

START = date(2025, 9, 1)            # a Monday
N_WEEKS = 13
DAYS = [START + timedelta(days=i) for i in range(N_WEEKS * 7)]
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

AGENCY_RATE = 22.40                 # $ billed per agency hour
# Agency hours per week: heavy early in the fall, easing later
AGENCY_HOURS = [96, 104, 92, 88, 84, 76, 70, 64, 58, 56, 52, 50, 48]

# Logistic model for the chance a job-day has breakage. These weights are
# assumptions chosen to produce a plausible pattern; the analysis has to find
# them again from the data, the way it would with real records.
BREAKAGE_LOGIT = {"intercept": -5.7, "move_back": 2.9, "late_move_back": 1.8,
                  "tired": 1.0, "temp": 0.6, "new_hire": 0.4}


def _people(rng):
    """Staff list: three crew leads, steady techs, a stream of new hires who mostly
    leave inside 90 days, plus shop and office staff."""
    rows = []
    for i in range(1, 4):
        rows.append(dict(person=f"Lead {i}", role="crew_lead", wage=17.50,
                         hired=START - timedelta(days=int(rng.integers(400, 1500))), left=None))
    for i in range(1, 9):
        rows.append(dict(person=f"Tech {i:02d}", role="tech", wage=float(rng.choice([15.50, 16.00, 16.50])),
                         hired=START - timedelta(days=int(rng.integers(120, 900))), left=None))
    # New hires arrive through the fall; most leave within a few weeks
    for i in range(9, 21):
        hired = START + timedelta(days=int(rng.integers(0, N_WEEKS * 7 - 14)))
        hired -= timedelta(days=hired.weekday())                        # start on a Monday
        stays = rng.random() < 0.3
        left = None if stays else hired + timedelta(days=int(rng.integers(10, 60)))
        if left is not None and left >= START + timedelta(days=N_WEEKS * 7):
            left = None                                                  # still employed at the end of the data
        rows.append(dict(person=f"Tech {i:02d}", role="tech", wage=15.50, hired=hired, left=left))
    rows += [dict(person="Shop 1", role="shop", wage=17.00, hired=START - timedelta(days=700), left=None),
             dict(person="Shop 2", role="shop", wage=18.25, hired=START - timedelta(days=300), left=None),
             dict(person="Office 1", role="office", wage=21.00, hired=START - timedelta(days=900), left=None),
             dict(person="Office 2", role="office", wage=23.50, hired=START - timedelta(days=500), left=None)]
    df = pd.DataFrame(rows)
    df["left"] = df["left"].where(df["left"].notna(), None)
    return df


def _time_entries(rng, people):
    """Hours per person per day. Field days run a little past 8 on average, so
    weekly overtime builds up from ordinary long weekdays, not emergencies."""
    rows = []
    mean = {"crew_lead": 8.6, "tech": 8.25, "shop": 8.8, "office": 8.4}
    for p in people.itertuples():
        for d in DAYS:
            if d < p.hired or (p.left is not None and d > p.left):
                continue
            wd = d.weekday()
            if wd >= 5:
                if rng.random() < 0.015 and p.role in ("crew_lead", "tech"):
                    rows.append((p.person, d, round(float(rng.uniform(3, 6)), 2)))
                continue
            if rng.random() < (0.07 if p.role == "tech" else 0.03):       # day off / sick
                continue
            h = rng.normal(mean[p.role], 0.9)
            if rng.random() < 0.06:
                h += rng.uniform(1.5, 3.0)                                  # a long day
            rows.append((p.person, d, round(float(np.clip(h, 4, 12.5)), 2)))
    t = pd.DataFrame(rows, columns=["person", "date", "hours"])
    t["date"] = pd.to_datetime(t["date"])
    return t


def _job_days(rng, people, time):
    """Each weekday, the field staff who worked plus that day's agency temps are
    split into crews. A crew on a job for a day is one job-day."""
    roles = people.set_index("person")["role"]
    hired = pd.to_datetime(people.set_index("person")["hired"])
    time = time.assign(week=time["date"] - pd.to_timedelta(time["date"].dt.weekday, unit="D"))
    before = (time.sort_values("date").groupby(["person", "week"])["hours"].cumsum() - time["hours"])
    hours_before = dict(zip(zip(time["person"], time["date"]), before))

    move_back_p = {0: 0.17, 1: 0.14, 2: 0.12, 3: 0.13, 4: 0.15}
    rows, job_no, temp_no = [], 1000, 0
    for d in sorted(time["date"].unique()):
        d = pd.Timestamp(d)
        if d.weekday() >= 5:
            continue
        week = (d - pd.Timestamp(START)).days // 7
        field = [p for p in time.loc[time["date"] == d, "person"] if roles[p] in ("crew_lead", "tech")]
        n_temps = int(rng.poisson(AGENCY_HOURS[week] / 5 / 8))
        temps = [f"Agency {temp_no + i}" for i in range(n_temps)]
        temp_no += n_temps
        leads = [p for p in field if roles[p] == "crew_lead"]
        others = [p for p in field if roles[p] == "tech"] + temps
        rng.shuffle(others)
        n_crews = max(len(leads), round((len(field) + n_temps) / 3))
        crews = [[l] for l in leads] + [[] for _ in range(n_crews - len(leads))]
        for i, p in enumerate(others):
            crews[i % n_crews].append(p)
        for crew in crews:
            if len(crew) < 1:
                continue
            job_no += 1
            led = crew[0] in leads
            stage_mb = rng.random() < move_back_p[d.weekday()] * (1.6 if led else 0.5)   # leads get the big move-backs
            members = [m for m in crew if not m.startswith("Agency")]
            tired_h = max((hours_before.get((m, d), 0.0) for m in members), default=0.0)
            new = any((d - hired[m]).days < 90 for m in members)
            temp = any(m.startswith("Agency") for m in crew)
            late = d.weekday() >= 3
            x = (BREAKAGE_LOGIT["intercept"] + BREAKAGE_LOGIT["move_back"] * stage_mb
                 + BREAKAGE_LOGIT["late_move_back"] * (stage_mb and late)
                 + BREAKAGE_LOGIT["tired"] * (tired_h >= 32) + BREAKAGE_LOGIT["temp"] * temp
                 + BREAKAGE_LOGIT["new_hire"] * new)
            broke = rng.random() < 1 / (1 + np.exp(-x))
            events = (1 + int(rng.random() < 0.2)) if broke else 0
            cost = round(float(sum(rng.lognormal(5.7, 0.9) for _ in range(events))), 2)
            planned = len(crew) + int(rng.random() < 0.1)                    # sometimes someone doesn't show
            rows.append(dict(job_day_id=f"JD{len(rows) + 1:04d}", job=f"J-{job_no}", date=d,
                             weekday=WEEKDAYS[d.weekday()], stage="move_back" if stage_mb else
                             str(rng.choice(["pack_out", "cleaning", "mitigation", "delivery", "warehouse"])),
                             crew_size=len(crew), planned_size=planned, crew_lead=led,
                             members=";".join(crew), max_hours_before=round(tired_h, 2),
                             has_temp=temp, has_new_hire=new, breakage_events=events, breakage_cost=cost))
    return pd.DataFrame(rows)


VENDORS = {   # category -> (vendor, typical amount, payments per 13 weeks)
    "Rent":                   ("Landlord",               7_200, 3),
    "Insurance":              ("Insurance carriers",     3_900, 3),
    "Fuel":                   ("Fuel supplier",            980, 13),
    "Packing supplies":       ("Packaging supplier",       760, 13),
    "Dumpsters":              ("Dumpster hauler",          395, 22),
    "Equipment & tools":      ("Equipment vendors",      1_150, 6),
    "Vehicle maintenance":    ("Repair shops",             640, 8),
    "Software & phones":      ("Software vendors",       1_480, 3),
    "Utilities":              ("Utilities",                930, 3),
    "Other operating":        ("Various",                  520, 13),
}
ONE_TIME = [("Consulting", "Consulting engagement", 24_000),
            ("Legal", "Collections attorney", 5_800),
            ("Building repair", "HVAC repair", 8_900)]
PAYROLL_TAX = 0.081


def _ledger(rng, people, time):
    """Spending ledger, one row per payment, in the shape of an accounting export."""
    rows = []
    wages = people.set_index("person")["wage"]
    t = time.assign(week=time["date"] - pd.to_timedelta(time["date"].dt.weekday, unit="D"))
    wk = t.groupby(["person", "week"])["hours"].sum().reset_index()
    wk["ot"] = (wk["hours"] - 40).clip(lower=0)
    wk["pay"] = wk["person"].map(wages) * (wk["hours"] - wk["ot"] + 1.5 * wk["ot"])
    for w, g in wk.groupby("week"):
        payday = w + pd.Timedelta(days=9)                     # paid the following Wednesday
        rows.append((payday, "Payroll", "Wages", "Employees", round(g["pay"].sum(), 2)))
        rows.append((payday, "Payroll", "Employer payroll taxes", "Tax agencies", round(g["pay"].sum() * PAYROLL_TAX, 2)))
    for i, h in enumerate(AGENCY_HOURS):
        rows.append((pd.Timestamp(START) + pd.Timedelta(days=7 * i + 11), "Bill", "Temp agency labor",
                     "Staffing agency", round(h * AGENCY_RATE, 2)))
    end = pd.Timestamp(START) + pd.Timedelta(days=N_WEEKS * 7 - 1)
    for cat, (vendor, amount, n) in VENDORS.items():
        for k in range(n):
            day = pd.Timestamp(START) + pd.Timedelta(days=int((k + rng.uniform(0, 0.9)) * N_WEEKS * 7 / n))
            rows.append((min(day, end), "Bill", cat, vendor, round(float(amount * rng.uniform(0.85, 1.15)), 2)))
    for cat, vendor, amount in ONE_TIME:
        rows.append((pd.Timestamp(START) + pd.Timedelta(days=int(rng.integers(5, 85))), "Bill", cat, vendor, float(amount)))
    led = pd.DataFrame(rows, columns=["date", "type", "category", "vendor", "amount"])
    led["recurring"] = ~led["category"].isin([c for c, _, _ in ONE_TIME])
    return led.sort_values("date").reset_index(drop=True)


def _revenue(rng, ledger):
    """Invoiced revenue per week. Labor runs a little under 60% of it."""
    labor = ledger[ledger["category"].isin(["Wages", "Employer payroll taxes", "Temp agency labor"])]
    weekly = labor.groupby(pd.Grouper(key="date", freq="W-SUN"))["amount"].sum()
    rev = (weekly / rng.uniform(0.50, 0.66, len(weekly))).round(2)
    return rev.rename("invoiced").reset_index().rename(columns={"date": "week_ending"})


def main():
    rng = np.random.default_rng(SEED)
    people = _people(rng)
    time = _time_entries(rng, people)
    job_days = _job_days(rng, people, time)
    ledger = _ledger(rng, people, time)
    revenue = _revenue(rng, ledger)
    agency = pd.DataFrame({"week": [pd.Timestamp(START) + pd.Timedelta(weeks=i) for i in range(N_WEEKS)],
                           "agency_hours": AGENCY_HOURS})
    DATA.mkdir(exist_ok=True)
    for name, df in [("people", people), ("time_entries", time), ("job_days", job_days),
                     ("ledger", ledger), ("revenue", revenue), ("agency_hours", agency)]:
        df.to_csv(DATA / f"{name}.csv", index=False)
    print(f"Wrote data/: {len(people)} people, {len(time):,} time entries, {len(job_days)} job-days "
          f"({int((job_days['breakage_events'] > 0).sum())} with breakage), {len(ledger)} ledger lines.")


if __name__ == "__main__":
    main()
