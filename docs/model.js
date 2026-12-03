// The what-if model: the same formulas as src/costs.py and the money part of
// src/simulate.py, so the page and the notebooks agree (tests/test_whatif.py checks it).
function burden(p, wc) { return p.payroll_tax + wc; }
function loadedHour(p, wage, wc, overtime) { return wage * (overtime ? 1.5 : 1) * (1 + burden(p, wc)); }

function hireSavings(p, otHours, agencyHours, wc) {
  const reg = loadedHour(p, p.hire_wage, wc, false);
  const ot = (loadedHour(p, p.hire_wage, wc, true) - reg) * otHours * p.weeks_per_year;
  const agency = (p.agency_rate - reg) * agencyHours * p.weeks_per_year;
  return { overtime: ot, agency: agency, total: ot + agency };
}

function raiseCost(p, leadsPass, techsPass, wc, leadRaise, techFloor) {
  const b = 1 + burden(p, wc);
  const leads = leadsPass ? p.n_leads * leadRaise * p.hours_per_year * b : 0;
  const techs = techsPass ? p.tech_wages.reduce((s, w) => s + Math.max(techFloor - w, 0), 0) * p.hours_per_year * b : 0;
  const bonus = leadsPass ? p.n_leads * p.lead_bonus_per_hour * 40 * p.pilot_weeks * b : 0;
  return { leads: leads, techs: techs, bonus: bonus, ongoing: leads + techs };
}

// inputs: {wc, hires, retention, breakageDrop, leadsPass, techsPass, leadRaise, techFloor}
function whatIf(p, x) {
  const cover = x.retention + (1 - x.retention) * 0.5;      // a quit is replaced, covering about half the year
  const hires = hireSavings(p, x.hires >= 1 ? 40 * cover : 0, x.hires >= 2 ? 40 * cover : 0, x.wc);
  const breakage = p.breakage_per_year * x.breakageDrop;
  const raises = raiseCost(p, x.leadsPass, x.techsPass, x.wc, x.leadRaise, x.techFloor);
  return { hires: hires.total, breakage: breakage, raises: raises.ongoing, bonus: raises.bonus,
           net: hires.total + breakage - raises.ongoing };
}

if (typeof module !== 'undefined') module.exports = { loadedHour, hireSavings, raiseCost, whatIf };
