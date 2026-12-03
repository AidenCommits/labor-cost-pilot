"""The generator is repeatable and the analysis finds the pattern built into the data."""
import numpy as np
import pandas as pd

import data
import generate_data as g
from breakage import factor_table, late_week_move_backs


def test_generator_is_repeatable():
    def build(seed):
        rng = np.random.default_rng(seed)
        p = g._people(rng)
        t = g._time_entries(rng, p)
        return g._job_days(rng, p, t)
    pd.testing.assert_frame_equal(build(g.SEED), build(g.SEED))


def test_overtime_is_hours_past_40():
    wk = data.weekly_hours()
    assert (wk["ot"] >= 0).all()
    assert ((wk["hours"] <= 40) == (wk["ot"] == 0)).all()
    assert np.allclose(wk["regular"] + wk["ot"], wk["hours"])


def test_ledger_labor_matches_time_entries():
    wk = data.weekly_hours()
    pay = (wk["wage"] * (wk["regular"] + 1.5 * wk["ot"])).sum()
    wages = data.ledger().query("category == 'Wages'")["amount"].sum()
    assert abs(wages - pay) < 1.0


def test_analysis_finds_move_back_and_late_week_pattern():
    jd = data.job_days()
    table = factor_table(jd)
    assert table.loc["Move-back day", "p"] < 0.001
    late = late_week_move_backs(jd)
    (a, n1), (c, n2) = late["late"], late["early"]
    assert a / n1 > c / n2 and late["p"] < 0.05
