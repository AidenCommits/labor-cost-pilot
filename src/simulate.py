"""
simulate.py - Monte Carlo of the 13-week crew accountability pilot.

The pilot hasn't happened, so this asks: given what the baseline shows and honest
ranges for what we don't know, how often do crews hit the breakage targets, and
how does the money come out?

Each draw picks one value for every uncertain input, simulates 13 weeks of
job-days, applies the pilot's pass rules, and prices the result. Thousands of
draws give a range instead of a single guess.

Uncertain inputs (each draw samples them):
  - the true baseline breakage rates (we only saw a handful of events)
  - how many late-week move-backs customers let us move to Monday-Wednesday
  - how much fresher crews cut the risk on move-backs that stay late in the week
  - how much a responsible leader with set duties cuts breakage
  - how many new hires stay past 90 days
  - the workers' comp rate
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from costs import A, hire_savings, raise_cost
from stats import rate_drop_pvalue


@dataclass
class Scenario:
    draws: int = 20_000
    weeks: int = 13
    shift_late_to_early: tuple = (0.3, 0.8)    # share of late-week move-backs moved earlier (uniform range)
    late_fatigue_mult: tuple = (0.6, 1.0)      # risk multiplier on move-backs still late in the week
    lead_effect_median: float = 0.75           # risk multiplier from a lead with set duties (lognormal)
    lead_effect_spread: float = 0.25           # sd of its log; 0.75 median spans about 0.45-1.2
    job_lead_strength: float = 0.7             # job leads get this power of the lead effect (weaker)
    hire_retention: tuple = (0.4, 0.7)         # share of hires who stay past 90 days, with onboarding
    other_targets_pass: float = 0.9            # chance a group also meets documentation and pace
    required_drop: float = 0.3                 # crew-lead crews pass if breakage falls at least this much (plan: 30%)
    hires: int = 2
    seed: int = 11


def baseline(jd):
    """Exposure (job-days) and breakage events by crew type and segment."""
    seg = np.where(~jd["move_back"], "other", np.where(jd["thu_fri"], "mb_late", "mb_early"))
    g = (jd.assign(segment=seg, crew=np.where(jd["crew_lead"], "crew_lead", "job_lead"))
           .groupby(["crew", "segment"]).agg(job_days=("job_day_id", "size"), events=("breakage_events", "sum")))
    return g.reindex(pd.MultiIndex.from_product([["crew_lead", "job_lead"], ["mb_early", "mb_late", "other"]]),
                     fill_value=0)


def targets(base, required_drop=0.5):
    """The pilot's pass lines, set from the baseline: crew-lead crews must cut their events
    per 100 job-days by required_drop; job-led crews must stay at or under half the
    crew-lead baseline (they start much lower, so they get a ceiling, not a percentage)."""
    cl = base.loc["crew_lead"]
    rate = cl["events"].sum() / cl["job_days"].sum() * 100
    return {"crew_lead_baseline": rate, "target": rate * (1 - required_drop), "job_lead_ceiling": rate / 2,
            "job_lead_baseline": base.loc["job_lead", "events"].sum() / base.loc["job_lead", "job_days"].sum() * 100}


def run(jd, tech_wages, sc=Scenario(), a=A):
    rng = np.random.default_rng(sc.seed)
    base = baseline(jd)
    weeks_obs = jd["date"].dt.to_period("W").nunique()
    tg = targets(base, sc.required_drop)
    cost_per_event = jd.loc[jd["breakage_events"] > 0, "breakage_cost"].sum() / jd["breakage_events"].sum()
    event_costs = (jd.loc[jd["breakage_events"] > 0, "breakage_cost"] / jd.loc[jd["breakage_events"] > 0, "breakage_events"]).to_numpy()
    jd_per_year = len(jd) / weeks_obs * a.weeks_per_year

    out = []
    for _ in range(sc.draws):
        shift = rng.uniform(*sc.shift_late_to_early)
        fatigue = rng.uniform(*sc.late_fatigue_mult)
        lead = float(np.exp(rng.normal(np.log(sc.lead_effect_median), sc.lead_effect_spread)))
        wc = rng.uniform(a.wc_low, a.wc_high)
        retention = rng.uniform(*sc.hire_retention)
        row = {"shift": shift, "fatigue": fatigue, "lead_effect": lead, "wc": wc, "retention": retention}
        base_rate_year, pilot_rate_year = 0.0, 0.0
        for crew in ("crew_lead", "job_lead"):
            b = base.loc[crew]
            # true baseline rate per job-day for each segment: Gamma posterior (Jeffreys prior)
            true = {s: rng.gamma(b.loc[s, "events"] + 0.5, 1 / max(b.loc[s, "job_days"], 1)) for s in b.index}
            share = {s: b.loc[s, "job_days"] / b["job_days"].sum() for s in b.index}
            late_kept = share["mb_late"] * (1 - shift)
            new_share = {"mb_early": share["mb_early"] + share["mb_late"] * shift, "mb_late": late_kept, "other": share["other"]}
            mult = lead if crew == "crew_lead" else lead ** sc.job_lead_strength
            rate_now = sum(true[s] * share[s] for s in true)
            rate_pilot = mult * (true["mb_early"] * new_share["mb_early"] + true["mb_late"] * fatigue * new_share["mb_late"]
                                 + true["other"] * new_share["other"])
            exposure = int(round(b["job_days"].sum() / weeks_obs * sc.weeks))
            events = rng.poisson(rate_pilot * exposure)
            observed = events / exposure * 100
            line = tg["target"] if crew == "crew_lead" else tg["job_lead_ceiling"]
            passed = observed <= line and rng.random() < sc.other_targets_pass
            row.update({f"{crew}_true_drop": 1 - rate_pilot / rate_now, f"{crew}_observed": observed,
                        f"{crew}_events": events, f"{crew}_pass": passed})
            weight = b["job_days"].sum() / len(jd)
            base_rate_year += rate_now * weight
            pilot_rate_year += rate_pilot * weight
        # Money, per year
        cover = retention + (1 - retention) * 0.5          # a quit is replaced, covering about half the year
        hires = hire_savings(40 * cover, 40 * cover if sc.hires >= 2 else 0, wc, a)["total"]
        cost_draw = float(rng.choice(event_costs, size=len(event_costs)).mean())    # bootstrap average cost per event
        breakage = (base_rate_year - pilot_rate_year) * jd_per_year * cost_draw
        rc = raise_cost(3 if row["crew_lead_pass"] else 0, tech_wages if row["job_lead_pass"] else [], wc, a)
        row.update({"hire_savings": hires, "breakage_savings": breakage, "raise_cost": rc["ongoing"],
                    "bonus": rc["lead_bonus_once"], "net_year_one": hires + breakage - rc["ongoing"] - rc["lead_bonus_once"],
                    "net_ongoing": hires + breakage - rc["ongoing"]})
        out.append(row)
    res = pd.DataFrame(out)
    res.attrs.update(targets=tg, cost_per_event=cost_per_event, job_days_per_year=jd_per_year)
    return res


def power(base_rate_per_100, job_days_per_week, base_weeks=13, lengths=(6, 9, 13, 18, 26),
          drops=(0.0, 0.25, 0.5), draws=20_000, seed=5):
    """How reliable is a pass/fail call for different pilot lengths?

    For each true drop in breakage, simulates both the baseline and the pilot, then reports:
      - pass_rule: share of pilots where the observed rate came in at or under half the baseline
                   (the plan's rule). With a true drop of 0, this is the chance of passing by luck.
      - test_power: share where a one-sided exact test finds a drop at p < 0.05.
    """
    rng = np.random.default_rng(seed)
    r = base_rate_per_100 / 100
    e_base = job_days_per_week * base_weeks
    rows = []
    for L in lengths:
        e_pilot = job_days_per_week * L
        for d in drops:
            xb = rng.poisson(r * e_base, draws)
            xp = rng.poisson(r * (1 - d) * e_pilot, draws)
            rule = (xb > 0) & (xp / e_pilot <= 0.5 * xb / e_base)
            pvals = np.array([rate_drop_pvalue(int(p), e_pilot, int(b), e_base) for p, b in zip(xp[:4000], xb[:4000])])
            rows.append({"pilot_weeks": L, "true_drop": d, "pass_rule": rule.mean(), "test_power": (pvals < 0.05).mean()})
    return pd.DataFrame(rows)


def thresholds(base_rate_per_100, job_days_per_week, cutoffs=(0.5, 0.4, 0.3, 0.2), base_weeks=13, weeks=13,
               drops=(0.0, 0.25, 0.5), draws=20_000, seed=6):
    """Pass rates under different pass lines. A cutoff of 0.3 means: pass if the observed
    rate fell at least 30% from the baseline. Shows the trade-off between passing by luck
    (true drop 0) and failing a crew that really improved (true drop 0.5)."""
    rng = np.random.default_rng(seed)
    r = base_rate_per_100 / 100
    e_base, e_pilot = job_days_per_week * base_weeks, job_days_per_week * weeks
    rows = []
    for d in drops:
        xb = rng.poisson(r * e_base, draws)
        xp = rng.poisson(r * (1 - d) * e_pilot, draws)
        for c in cutoffs:
            ok = (xb > 0) & (xp / e_pilot <= (1 - c) * xb / e_base)
            rows.append({"required_drop": c, "true_drop": d, "pass_rate": ok.mean()})
    return pd.DataFrame(rows).pivot(index="required_drop", columns="true_drop", values="pass_rate")
