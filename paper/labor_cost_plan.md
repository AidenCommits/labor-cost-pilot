# Labor Cost Plan

**Aiden Mineer** · Portfolio version, built on synthetic data

> **About this version.** I wrote the original plan for a restoration company where I work as a systems and data analyst. This public version keeps its structure, reasoning and methods, but the company, people, vendors and every figure are synthetic. They come from [`src/generate_data.py`](../src/generate_data.py) and the notebooks in this repo, so every number below can be re-run. The simulation section is new: it tests the pilot before it runs.

The company is short-staffed for the work it has, so about one in eight labor hours is paid at a premium (overtime or agency), and tired crews break more. This plan fills the steady gap with regular-time employees, schedules the riskiest work early in the week, and ties raises to measured results, so labor cost grows more slowly than the work.

## The request at a glance

Approve four changes that start in December and January, with pay decided the week of April 6 from 13 weeks of results.

1. **Fill the steady gap at regular-time rates.** Hire one field employee now and a second once premium hours stay high for four more weeks. Each hour moved off overtime or agency labor costs $3 to $10 less.
2. **Schedule the riskiest work early in the week, and lead every crew.** Move-backs on Monday to Wednesday broke something on 3 of 33 days; on Thursday and Friday, 9 of 18. Plan days to 8 hours, check hours every Thursday, and put one responsible leader on every crew. None of this changes anyone's pay.
3. **Keep the people we hire.** Onboarding under a crew leader, check-ins at 30, 60 and 90 days, and two hiring channels cheaper than the agency.
4. **Targeted raises, decided in April.** Crew leads to $19.50 and a $17 floor for techs past 90 days, paid only if their crews hit the breakage targets.

| Per year | Workers' comp 4% | Workers' comp 18% |
| --- | ---: | ---: |
| Raises, only if the pilot passes | $53,600 | $60,300 |
| Two hires replacing 80 overtime and agency hours a week | $28,500 saved | $26,300 saved |
| Breakage cut in half | $22,900 saved | $22,900 saved |

The counted savings cover about 80% to 95% of the raises' cost, before fewer early quits are counted. If the targets are missed, no raises are paid and the savings are kept.

## The goal: lower labor cost for the work we do

Growth needs more labor, so the goal isn't a smaller payroll. It's a lower labor cost for each dollar of work, which means paying regular rates for regular work and losing less to breakage and turnover.

| Measure | Today | Why it matters |
| --- | --- | --- |
| Labor cost as a share of invoiced revenue | 56% | The outcome management cares about, tracked on a 3-month rolling basis |
| Share of labor hours paid at a premium (overtime or agency) | 13% | The main thing this plan changes |
| Overtime hours per week | About 45 | Part of the premium share |
| Breakage events per 100 job-days, crews with a crew lead | 8.9 | The pilot's measure |

## Where the money goes

Labor made up $218,200 of the $308,300 spent on recurring costs over 13 weeks: 71%. No other cost comes close.

| Spending, 13 weeks | Amount | Share of recurring |
| --- | ---: | ---: |
| Employee wages | $182,400 | 59% |
| Temp agency labor | $21,000 | 7% |
| Employer payroll taxes | $14,800 | 5% |
| **Labor total** | **$218,200** | **71%** |
| All other recurring costs | $90,100 | 29% |
| One-time items (consulting, collections attorney, building repair) | $38,700 | Left out |

![Recurring spending by category](../images/spending_by_category.png)

*Notebook: [01_where_the_money_goes](../notebooks/01_where_the_money_goes.ipynb)*

## Short-staffed: what the premium hours cost

There aren't enough people for the work, so the gap is covered three expensive ways: overtime, agency temps, and new hires who leave before they're trained.

| One hour of field work, $15.50 starting wage | Cost to the company |
| --- | ---: |
| Overtime hour | $26.06 – $29.32 |
| Agency temp (billed rate) | $22.40 |
| Regular-time hour from an employee | $17.38 – $19.55 |

*Employee costs include 8.1% payroll tax plus workers' comp at 4% (low) or 18% (high).*

- **Overtime is steady:** about 45 hours a week, roughly $60,600 a year in wages. It never dropped below 32 hours in a week, so most of a full-time person's work is there every week.
- **It comes from long weekdays, not emergencies:** the typical overtime week ran 3 hours past 40, and weekend hours were 0.2% of the total. Shop and office staff produce 27% of the overtime, though their work isn't billed to jobs.
- **Agency hours are heavier still:** 72 a week on average, falling from 96 in September to 48 by late November.
- **Turnover wastes training:** 12 field techs were hired in 13 weeks and 7 left within 90 days, after logging 1,320 hours.

![Premium hours by week](../images/premium_hours_by_week.png)

*Notebook: [02_premium_hours](../notebooks/02_premium_hours.ipynb)*

## What drives breakage

Breakage happens on move-backs (returning cleaned contents to the customer's home), and mostly late in the week when crews are tired. It cost $11,400 over 13 weeks, about $45,700 a year at that pace.

Every job-day was tested against the crew that worked it: 368 job-days, 15 with breakage.

| Crew condition | Breakage with it | Without it | How sure |
| --- | --- | --- | --- |
| Move-back day | 12 of 51 (24%) | 3 of 317 (0.9%) | Very clear (p < 0.001) |
| Move-back on Thursday or Friday (move-backs only) | 9 of 18 (50%) | 3 of 33 (9%) | Clear (p = 0.002) |
| Thursday or Friday (all job-days) | 11 of 147 (7%) | 4 of 221 (1.8%) | Suggestive (p = 0.01) |
| Someone on the crew already at 32+ hours that week | 6 of 65 (9%) | 9 of 303 (3.0%) | Suggestive (p = 0.03) |
| Agency temp on the crew | 6 of 110 (5%) | 9 of 258 (3.5%) | Not enough data |
| A hire under 90 days on the crew | 10 of 226 (4%) | 5 of 142 (3.5%) | Not enough data |
| Fewer people showed up than scheduled | 2 of 44 (5%) | 13 of 324 (4.0%) | Not enough data |

*p is a two-sided Fisher exact test, written out in [`src/stats.py`](../src/stats.py).*

- **Fatigue fits the pattern,** but tiredness and the day of the week overlap almost completely: no one reaches 32 hours before Thursday. The data can't separate tired crews from end-of-week rushing. Both are workload problems with the same fix: move-backs early in the week, and hours kept down.
- **Temps and new hires** show no clear effect yet. Recording who was involved in each event will settle it.
- **It's a small sample.** Fifteen breakage days can mislead, so the notebook re-runs as the pilot's data comes in.

![Move-backs by weekday](../images/move_backs_by_weekday.png)

*Notebook: [03_breakage_drivers](../notebooks/03_breakage_drivers.ipynb)*

## Part 1: fill the steady gap at regular-time rates

Hire for the work that's there every week, and keep overtime and agency labor for the peaks. Hiring too many people would trade one cost for another in a slow month, so headcount grows by a rule, not a guess.

- **Hire one field employee now.** Overtime plus agency hours have been above 94 every week.
- **Add a second** if, once the first hire starts, overtime plus agency hours still stay above 60 a week for four straight weeks.
- **Keep using the rule as volume grows:** add a person when premium hours stay above 60 a week for four weeks, and hold hiring when they fall below 20.
- **Hire directly** through a job board or referrals (Part 3) rather than buying out agency temps.

| Two hires replacing 80 premium hours a week | Per year |
| --- | ---: |
| 40 overtime hours a week moved to regular time | $18,100 – $20,300 saved |
| 40 agency hours a week moved to regular time | $5,900 – $10,500 saved |
| **Total** | **$26,300 – $28,500 saved** |

*Higher workers' comp makes overtime more expensive to keep but agency hours cheaper to keep, so the total moves less than either part. New hires only pay off if they stay, which is why Part 3 matters as much as this one.*

## Part 2: safer scheduling and crew accountability

Schedule the riskiest work when crews are fresh, plan to 40 hours, and give every crew one responsible leader. No one's pay changes, and these steps cost almost nothing.

**Scheduling**

- **Move-backs Monday to Wednesday** whenever the customer allows. When one has to run Thursday or Friday, staff it with people under 32 hours that week, and with the crew lead.
- **Plan days to 8 hours.** When a job will run long, the lead calls it in before going past, and a manager decides: finish today on overtime, or return tomorrow.
- **Check hours every Thursday.** A report lists everyone at 32 hours or more; Friday's work goes first to people under 40.
- **Approve overtime before it happens.** Emergencies go ahead and are marked so they're counted separately.
- **Hold shop and office work to 40 hours.** These roles produce 27% of overtime and aren't billed to jobs.

**Crew accountability: the 13-week pilot, January 5 to April 3**

- **One responsible leader on every crew, every day.** The three designated crew leads lead their own crews. On days crews split, an experienced tech is named job lead in the app when the schedule is made.
- **The leader's six duties:** a walkthrough before work starts; fragile and high-value items assigned to the most experienced people; watching the work through the day; before and after photos the same day; sign-off in the app; damage reported right away. Reporting never counts against anyone; hiding it does.
- **Loading and storage:** a warehouse lead is present for every truck load and bay stack, and writes a short loading and stacking standard.
- **Solo movers** handle packed boxes, deliveries, warehouse moves and debris only. Furniture, fragile items and final placement on move-backs need a lead or a second person.

## Part 3: keep the people we hire

Most new field workers leave within 90 days, so every hire in Part 1 has to be one who stays.

- **A responsible leader from day one,** because every crew now has one. That's the onboarding most early quitters never get.
- **A first-two-weeks checklist** in the app, and check-ins at 30, 60 and 90 days.
- **One exit question** when anyone leaves: why?
- **Two cheaper ways to hire,** tested alongside the agency:
  - A job board for 30 days, starting with a free post and capping any sponsored budget, with screening questions for reliable transportation, early starts and lifting.
  - Employee referrals, with a $100–$150 bonus paid once the referred hire passes 90 days.
- **The hiring source is recorded** for every new hire, so 90-day retention shows which channel works.

## Part 4: targeted pay, decided in April with evidence

Raises are a retention tool, so they go where people quit and where breakage happens, and only after the results are in. No one's pay changes during the pilot. At the April review, management sees each group's results next to the savings measured so far, then decides.

| Group | If its crews pass | If they don't |
| --- | --- | --- |
| Designated crew leads (3) | A one-time bonus of $1 for every pilot hour, up to 40 a week, and a raise from $17.50 to $19.50 | No bonus and no raise |
| Techs | Every tech past 90 days moves to at least $17, up from $15.50–$16.50 | No raise |

- **The 90-day step becomes a standing rule:** every new tech moves to $17 after 90 days and a crew lead's sign-off. It targets the point where most people leave, and it costs nothing for people who don't stay.
- **The bonus stops at 40 hours a week,** so it never rewards overtime.
- **Forfeiture:** a crew lead forfeits the bonus for knowingly failing to report damage on their job.
- **In writing before day one:** targets, baseline, bonus, forfeiture and both raises.

| Cost if both groups pass | Per year |
| --- | ---: |
| Crew lead bonus, one time | $1,750 – $1,970 |
| Crew leads, $17.50 → $19.50 | $14,000 – $15,700 |
| 13 techs on payroll to the $17 floor | $39,600 – $44,600 |
| **Total ongoing** | **$53,600 – $60,300** |

## How success is measured

Pilot measures are compared with the baseline per 100 job-days, so busy and slow weeks compare fairly.

| Pilot target (decides raises) | Crews led by a designated crew lead | Crews led by a job lead |
| --- | --- | --- |
| Breakage, events per 100 job-days | Down at least 30%, from 8.9 to 6.3 or fewer (see the simulation below for why not 50%) | No higher than 4.5 |
| Documentation (photos and sign-off, same day) | At least 90% of jobs | At least 80% of jobs |
| Same pace (labor hours per job, adjusted for size) | No more than 15% above baseline | No more than 25% above baseline |

| Company target (management's, not tied to anyone's pay) | Today | By the April review |
| --- | --- | --- |
| Share of labor hours paid at a premium | 13% | 8% or less |
| Overtime hours per week | About 45 | 25 or fewer |
| Move-backs scheduled Thursday or Friday | 18 of 51 | As few as customers allow |
| Labor cost as a share of invoiced revenue | 56% | Below baseline, and falling |

- **Events, not dollars, decide breakage,** so one expensive item can't decide the pilot.
- **The pace target does double duty:** it shows breakage fell because jobs were run better, not slower.
- **No overtime target is tied to pay,** so no one has a reason to work hours they don't log.

## Testing the pilot before it runs

The pilot hasn't happened, so I simulated it. Each of 20,000 runs picks a value for everything still unknown, simulates 13 weeks of job-days, applies the pass rules and prices the result. The unknowns include the true breakage rates, how many move-backs customers let us move earlier, how much fresher crews help, how much a responsible lead helps, how many hires stay, and workers' comp. The model is in [`src/simulate.py`](../src/simulate.py).

**The money.** With the 30% pass line the plan uses, it comes out at break-even or better in just under half of simulated pilots (46%). The downside is limited by design. When crews don't pass, no raises are paid, and the median result is about $39,200 a year saved from hiring and scheduling. When both groups pass, the counted savings cover about 80% of the raises, a median gap of about $11,400 a year. That gap is what lower turnover has to close, and the research below suggests it can.

![Simulated net savings](../images/net_savings_distribution.png)

**What decides it.** How much breakage falls depends mostly on the lead effect: how much a responsible leader with set duties actually helps. That's the one input only the pilot can measure.

![What drives the drop in breakage](../images/what_drives_the_drop.png)

**Can 13 weeks tell?** This was the most useful finding. With about 15 crew-lead job-days a week and a baseline of 8.9 events per 100, a 13-week pilot sees roughly 8 to 17 events. Under the original "cut breakage in half" rule, a crew that truly halves its breakage passes only about half the time, because random noise pushes the count above the line as often as below it. Running the pilot longer doesn't fix that, since the line sits right on the true effect.

![Pilot reliability by length](../images/pilot_reliability.png)

| Pass line for crew-lead crews | No real change | True drop of 25% | True drop of 50% |
| --- | ---: | ---: | ---: |
| Must drop 50% (original) | 3% pass | 17% pass | 54% pass |
| Must drop 30% (recommended) | 15% pass | 43% pass | 80% pass |

So the plan uses a 30% line. Crews that truly cut breakage by 40% or more then fail about a quarter of the time instead of about half. Raises paid without a real improvement stay under 2% of simulated pilots, because a crew has to clear the line and also meet the documentation and pace targets.

*Notebook: [04_pilot_simulation](../notebooks/04_pilot_simulation.ipynb). Try your own assumptions on the [what-if page](https://aidencommits.github.io/labor-cost-pilot/).*

## Timeline

| When | What |
| --- | --- |
| December | First hire posted; job board post and referral bonus; app changes; Thursday hours report; terms in writing |
| January 5 | Pilot and scheduling rules start together, so the baseline stays clean |
| February 16 | Check-in: re-run the breakage notebook; targets don't change after this |
| April 3 | Pilot ends |
| Week of April 6 | Review: each group's results next to the savings measured so far; pay decided |

## Smaller cost items already under way

These are worth doing but small next to labor, so they run alongside the plan without needing their own approval.

| Item | Yearly run rate | Next step |
| --- | ---: | --- |
| Fuel | $53,000 | Log every fill-up by vehicle; 2 supplier quotes |
| Insurance | $47,300 | Loss runs to 1–2 independent agents before renewal |
| Packing supplies | $40,700 | Quotes from 2–3 packaging wholesalers on the top items |
| Dumpsters | $34,300 | Quotes from 2–3 haulers; check pull frequency |
| Equipment and tools | $26,500 | Rent-vs-buy check on the most-rented items |

## Risks and safeguards

| Risk | Safeguard |
| --- | --- |
| Work slows after we hire | Hiring follows a rule; overtime and agency labor stay for peaks |
| New hires leave within 90 days, like most do today | Onboarding under a leader, check-ins at 30, 60 and 90 days, the $17 step at 90 days, referrals |
| Raises are paid but breakage doesn't improve | Raises only if each group's own targets are met, fixed in writing before day one |
| Breakage gets hidden to protect a bonus | Reporting never counts against anyone; hiding it forfeits the bonus; damage found later is flagged |
| Crews slow down to avoid breakage or overtime | The pace target is pass/fail |
| Work goes off the clock to meet the overtime target | That target is management's and tied to no one's pay |
| The breakage pattern is chance | The notebook re-runs monthly, and the pass line was chosen with the noise measured (see the simulation) |

## Evidence and sources

Every figure in this paper can be re-run from the notebooks, which read the synthetic data in `data/`.

| Notebook | What it shows |
| --- | --- |
| [01_where_the_money_goes](../notebooks/01_where_the_money_goes.ipynb) | Spending by category, labor share, cost of one hour three ways, fixed-cost items |
| [02_premium_hours](../notebooks/02_premium_hours.ipynb) | Overtime and agency hours by week, who works overtime, turnover, hiring savings |
| [03_breakage_drivers](../notebooks/03_breakage_drivers.ipynb) | Breakage by crew condition, with exact tests; the pilot's baseline |
| [04_pilot_simulation](../notebooks/04_pilot_simulation.ipynb) | Monte Carlo of the pilot, what drives it, reliability by length and pass line |

**Research behind the pilot**

| Study | What it found | What it means here |
| --- | --- | --- |
| [Coviello, Deserranno & Persico (2022)](https://www.journals.uchicago.edu/doi/10.1086/720397), a large US retailer | After a minimum-wage increase, productivity rose 6.6% in stores with strong monitoring and fell 9.4% where monitoring was weak | Supervision is what makes higher pay work, so pay follows the accountability pilot |
| [Emanuel & Harrington](https://www.newyorkfed.org/research/staff_reports/sr1182), warehouse workers at a large firm | A $1/hr raise halved departures, cut absences 18.6%, raised productivity 5.7%, and the gains fully covered the cost | Higher pay for the right roles can pay for itself |
| [Dal Bó, Finan & Rossi (2013)](https://www.nber.org/papers/w18156), randomized hiring experiment in Mexico | Higher posted wages drew abler applicants with no loss of motivation, and raised acceptance rates | Supports the $17 floor for hiring and keeping people |
| [Friebel, Heinz, Hoffman & Zubanov](https://www.nber.org/papers/w25920), field experiment at a grocery chain | A referral program cut attrition 15% and lowered labor costs; bigger bonuses brought more but lower-quality referrals | Supports a modest referral bonus, paid after 90 days |
| [Gneezy & List (2006)](https://www.nber.org/papers/w12063), field experiment | A surprise higher wage raised effort for only the first few hours | A raise alone isn't enough, so this one is tied to responsibility and earned by results |
