"""The cost formulas, checked against numbers worked out by hand."""
import pytest

from costs import A, hire_savings, hour_costs, loaded_hour, raise_cost


def test_loaded_hour_regular_and_overtime():
    # $15.50 wage, 8.1% payroll tax, 4% workers' comp -> $15.50 x 1.121
    assert loaded_hour(15.5, 0.04) == pytest.approx(17.3755)
    assert loaded_hour(15.5, 0.04, overtime=True) == pytest.approx(26.06325)


def test_overtime_always_costs_more_than_regular_time():
    h = hour_costs()
    for case in (0, 1):                                   # low and high workers' comp
        assert h["Overtime hour"][case] > h["Regular-time hour"][case]


def test_hire_savings_by_hand():
    s = hire_savings(40, 40, 0.04)
    reg, ot = 15.5 * 1.121, 15.5 * 1.5 * 1.121
    assert s["overtime"] == pytest.approx((ot - reg) * 40 * 52)
    assert s["agency"] == pytest.approx((22.40 - reg) * 40 * 52)
    assert s["total"] == pytest.approx(s["overtime"] + s["agency"])


def test_no_premium_hours_means_no_savings():
    assert hire_savings(0, 0, 0.18)["total"] == 0


def test_raise_cost_by_hand():
    rc = raise_cost(n_leads=3, tech_wages=[15.0, 16.0, 17.5], wc=0.04)
    b = 1.121
    assert rc["lead_raises"] == pytest.approx(3 * 2.00 * 2080 * b)
    assert rc["tech_floor"] == pytest.approx((2.00 + 1.00 + 0) * 2080 * b)    # no cut for anyone above the floor
    assert rc["lead_bonus_once"] == pytest.approx(3 * 1.00 * 40 * 13 * b)
    assert rc["ongoing"] == pytest.approx(rc["lead_raises"] + rc["tech_floor"])


def test_nobody_passes_means_no_raise():
    assert raise_cost(0, [], 0.18)["ongoing"] == 0
