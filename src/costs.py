"""
costs.py - the cost model behind the plan.

Every dollar figure in the plan comes from these few formulas, so they live in one
place and are covered by tests. Workers' comp is the least certain input, so most
figures are given as a range: low and high workers' comp.
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Assumptions:
    payroll_tax: float = 0.081           # employer share: FICA plus unemployment
    wc_low: float = 0.04                 # workers' comp as a share of wages, low case
    wc_high: float = 0.18                # high case
    hire_wage: float = 15.50             # starting wage for a new field employee, $/hr
    agency_rate: float = 22.40           # agency's billed rate, $/hr
    weeks_per_year: int = 52
    hours_per_year: int = 2080           # 40 hours x 52 weeks
    lead_wage_now: float = 17.50
    lead_wage_new: float = 19.50
    tech_floor: float = 17.00            # pay floor for techs past 90 days, if the pilot passes
    lead_bonus_per_hour: float = 1.00    # one-time, for pilot hours up to 40 a week
    pilot_weeks: int = 13
    wc: dict = field(default_factory=dict)

    def burden(self, wc):
        """Employer cost on top of each $1 of wages."""
        return self.payroll_tax + wc


A = Assumptions()


def loaded_hour(wage, wc, overtime=False, a=A):
    """What one hour of an employee costs the company."""
    return wage * (1.5 if overtime else 1.0) * (1 + a.burden(wc))


def hour_costs(wage=None, a=A):
    """Cost of one field hour three ways, at low and high workers' comp."""
    wage = a.hire_wage if wage is None else wage
    return {
        "Overtime hour": (loaded_hour(wage, a.wc_low, True, a), loaded_hour(wage, a.wc_high, True, a)),
        "Agency hour (billed)": (a.agency_rate, a.agency_rate),
        "Regular-time hour": (loaded_hour(wage, a.wc_low, False, a), loaded_hour(wage, a.wc_high, False, a)),
    }


def hire_savings(ot_hours_per_week, agency_hours_per_week, wc, a=A):
    """Yearly savings when employees at regular time take over premium hours."""
    reg = loaded_hour(a.hire_wage, wc, False, a)
    ot_saved = (loaded_hour(a.hire_wage, wc, True, a) - reg) * ot_hours_per_week
    agency_saved = (a.agency_rate - reg) * agency_hours_per_week
    return {"overtime": ot_saved * a.weeks_per_year, "agency": agency_saved * a.weeks_per_year,
            "total": (ot_saved + agency_saved) * a.weeks_per_year}


def raise_cost(n_leads, tech_wages, wc, a=A):
    """Yearly cost of the pilot's raises, plus the one-time lead bonus.
    tech_wages: current wages of the techs who would move up to the floor."""
    b = 1 + a.burden(wc)
    leads = n_leads * (a.lead_wage_new - a.lead_wage_now) * a.hours_per_year * b
    techs = sum(max(a.tech_floor - w, 0) for w in tech_wages) * a.hours_per_year * b
    bonus = n_leads * a.lead_bonus_per_hour * 40 * a.pilot_weeks * b
    return {"lead_raises": leads, "tech_floor": techs, "lead_bonus_once": bonus, "ongoing": leads + techs}
