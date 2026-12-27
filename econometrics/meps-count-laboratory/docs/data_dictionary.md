# Data dictionary and analytic rules

Data source: AHRQ (2025a, 2025b). Public-use identifiers are retained solely for permitted within-MEPS statistical linkage. The source crosswalk CSV supplies direct variable mappings.

| Derived field | Definition / source | Handling |
| --- | --- | --- |
| person_id | `MEPS_` + DUPERSID | Unique in person file; stable text linkage to SEM data |
| year / panel | 2023 / PANEL | Calendar year and original panel |
| weight / stratum / psu | PERWT23F / VARSTR / VARPSU | Positive weight for population-oriented analysis; nest PSUs within strata |
| age | AGE31X | Earlier-round age, not necessarily January 1 age; negative codes missing |
| female | SEX=2 versus SEX=1 | Source binary sex coding, not gender identity |
| health | RTHLTH31 | 1 excellent through 5 poor; other codes missing |
| income_ratio | POVLEV23 / 100 | Poverty-threshold units; genuine negative income retained |
| insured | INSCOV23=1 or 2 versus 3 | Any annual private/public-only coverage versus uninsured all year; not coverage at each visit |
| office | OBTOTV23 | Office-based provider visits, including nonphysician providers |
| emergency | ERTOT23 | Emergency room visits |
| inpatient | IPDIS23 | Hospital discharges, not nights |
| prescriptions | RXTOT23 | Prescribed medicine purchases including refills, not unique drugs |
| outpatient | OPTOTV23 | Hospital outpatient department provider visits |
| office_event_records | Number of HC-248G rows per person | Unique EVNTIDX; includes all dates for reconciliation |
| office_unknown_date | Number of events without 2023 year and valid month 1..12 | Those people excluded from monthly analysis |
| event_total_matches | office_event_records equals office | Monthly eligibility requires true |
| months_with_office | Sum of monthly any-use indicators | Integer 0..12 only in monthly domain; otherwise missing |
| trials | 12 | Defined calendar-month trials; use only with monthly_eligible |
| month | 1..12 | Month in 2023, not survey round |
| office_month_count | Number of dated HC-248G events in month | Zero-filled only for monthly-eligible persons; otherwise missing |
| any_office_month | office_month_count > 0 | Missing outside monthly domain |
| service / count | Long-form annual service name and count | Five records per person; not five independent persons |

All utilization counts below zero become missing; zero is retained. Core covariates are age, sex indicator, earlier-round health, poverty ratio and annual coverage. No missing indicator or imputation is added for model covariates. People with missing source outcomes remain in the data; each fitted model additionally requires its outcome observed.

`stable_year` requires PSTATS31, PSTATS42, PSTATS53 in {11,13}, each matching INSCOP value equal to 1, a valid first-round beginning year before 2023 or beginning month January 2023, and calendar reference end in December 2023. This intentionally conservative teaching rule excludes institutional transitions, deaths, entrants, and household-status changes. It is an analyst-selected proxy for stable observation, not an official AHRQ full-year eligibility variable or proof that each day was observed. Begin/end dates are publicly month/year resolution. Sensitivity analysis should relax the rule with a carefully derived person-time measure rather than assign 12 observed months to everyone.

`adult` means AGE31X >=18. `positive_weight` means PERWT23F>0. `core_complete` requires the core covariates. `annual_eligible` is their intersection with stable_year. `monthly_eligible` additionally requires complete valid event dates and event-total agreement. These flags are stored separately so the sample flow is auditable. Data retain all source records to permit survey-domain analysis.

The person-month file repeats annual covariates and survey design fields. It does not establish monthly health status, causal timing, or a two-year panel. Use the person file for the grouped-binomial model. If fitting monthly equations, account for repeated observations at person level and the survey design, and consider month-specific baselines.

The person-service file repeats the person's weight. Do not sum these repeated weights as if each service row represented a separate member of the population. The joint fit uses the wide person file to avoid this error.

No exposure offset is used in the stable-year annual models: the reference exposure is one calendar year. For differing follow-up, the appropriate model is log(mu)=log(exposure)+X beta, under a defensible proportional-exposure assumption. Insurance-covered months are not automatically utilization-observed months.
