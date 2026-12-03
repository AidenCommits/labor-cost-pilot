"""The simulation behaves sensibly at the extremes."""
import data
import simulate


def _techs():
    p = data.people()
    return p[(p["role"] == "tech") & p["left"].isna()]["wage"].tolist()


def test_simulation_is_repeatable():
    jd = data.job_days()
    a = simulate.run(jd, _techs(), simulate.Scenario(draws=300))
    b = simulate.run(jd, _techs(), simulate.Scenario(draws=300))
    assert a.equals(b)


def test_strong_effect_passes_more_than_no_effect():
    jd = data.job_days()
    none = simulate.Scenario(draws=1500, shift_late_to_early=(0, 0), late_fatigue_mult=(1, 1),
                             lead_effect_median=1.0, lead_effect_spread=0.0)
    strong = simulate.Scenario(draws=1500, shift_late_to_early=(0.9, 0.9), late_fatigue_mult=(0.5, 0.5),
                               lead_effect_median=0.5, lead_effect_spread=0.0)
    p_none = simulate.run(jd, _techs(), none)["crew_lead_pass"].mean()
    p_strong = simulate.run(jd, _techs(), strong)["crew_lead_pass"].mean()
    assert p_none < 0.15 < 0.6 < p_strong


def test_no_raise_is_paid_when_a_group_fails():
    jd = data.job_days()
    r = simulate.run(jd, _techs(), simulate.Scenario(draws=500))
    neither = r[~r["crew_lead_pass"] & ~r["job_lead_pass"]]
    assert (neither["raise_cost"] == 0).all()
    assert (neither["net_ongoing"] == neither["hire_savings"] + neither["breakage_savings"]).all()


def test_pass_by_luck_shrinks_with_longer_pilots():
    pw = simulate.power(9.0, 14.6, lengths=(6, 26), drops=(0.0,), draws=4000)
    luck = pw.set_index("pilot_weeks")["pass_rule"]
    assert luck[26] < luck[6]


def test_lower_pass_line_passes_more_crews():
    jd = data.job_days()
    strict = simulate.run(jd, _techs(), simulate.Scenario(draws=1500, required_drop=0.5))["crew_lead_pass"].mean()
    lenient = simulate.run(jd, _techs(), simulate.Scenario(draws=1500, required_drop=0.3))["crew_lead_pass"].mean()
    assert lenient > strict
