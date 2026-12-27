# MEPS Count Outcomes Laboratory

**One Health Policy | Econometrics for Health Economists | Version 1.0 | December 27, 2026**

Rebuild genuine 2023 MEPS analytic datasets, then progress from binomial outcomes to Poisson, negative binomial, hurdle, and multivariate count models. The year aligns with OHP's existing MEPS SEM Laboratory. These are teaching associations, not causal estimates of insurance effects.

## Reproduce

Python 3.11 or later is recommended (executed with Python 3.13). From this directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python code/build.py
python code/test_extraction.py
OPENBLAS_NUM_THREADS=1 python code/fit.py
python code/validate.py
```

On Windows activate `.venv\Scripts\activate` and run `python code/fit.py` without the environment-variable prefix. First execution requires internet access to AHRQ. Subsequent builds reuse the local source ZIPs. If a cached ZIP is corrupt, remove that ZIP and rerun. Each run overwrites this laboratory's generated files. Read AHRQ's data-use conditions before using the public-use files.

## Sources

AHRQ HC-251 is the 2023 Full-Year Consolidated file. HC-248G contains individual office-based provider events. The builder downloads Stata ZIPs from AHRQ, merges only within MEPS by DUPERSID, retains the identifier as text with the `MEPS_` prefix used by the SEM Laboratory, and records source URLs and SHA-256 checksums in `results/build_audit.json`. This is a new extraction aligned with the SEM year, not a modification of the existing SEM files (AHRQ, 2025a, 2025b).

## Outputs

| File | Unit | Verified rows | Purpose |
| --- | --- | ---: | --- |
| `data/person_2023.csv` | Person | 18,919 | Annual counts, bounded months-with-use outcome, covariates, flags, survey design |
| `data/person_month_2023.csv.gz` | Person-month | 227,028 | Monthly office counts and any-use indicators; preserves ineligible rows as missing outcomes |
| `data/person_service_2023.csv.gz` | Person-service | 94,595 | Five annual outcomes in long form for joint models |

All source people remain in the extracts. The common model domain has 14,141 adults with positive annual weights, complete core covariates, and a conservative stable-year rule. All 135,096 office events reconcile to their persons' OBTOTV23 totals; no undated/out-of-year events occurred in the downloaded release. See [data dictionary](docs/data_dictionary.md) for the rules, exclusions, and limits. Rebuilding from an updated AHRQ release may change these counts.

## Curriculum and implementation

| Lesson | Outcome and question | Implementation |
| --- | --- | --- |
| 1. Bernoulli/binomial | Any office use in a month; number of months with use out of 12 | Executed grouped-binomial mean model; survey score variance permits within-person month dependence |
| 2. Poisson | Annual office, emergency, inpatient counts | Executed weighted Poisson QMLE with stratified PSU score variance |
| 3. Negative binomial | Annual office counts | Executed NB2 with estimated alpha and survey score variance |
| 4. Hurdle | Any annual office use; positive counts | Executed logit plus zero-truncated Poisson; separate stage outputs |
| 5. Related count equations | Office, emergency, inpatient use | Executed stacked separate Poisson equations with cross-equation covariance and coefficient contrast |
| 6. Multivariate count likelihood | Office and emergency use | Executed shared-gamma Poisson mixture with equation-specific coefficients |
| 7. Model criticism | Zeros, tails, heterogeneity, competing assumptions | Exercises and answers; no automatic model-selection rule |
| 8. Later extensions | Zero inflation, more flexible dependence, longitudinal panels | Specified in instructor guide; not estimated in version 1.0 |

The stacked equations provide joint inference without a joint outcome distribution. The shared-gamma model is an actual joint likelihood but restricts dependence to positive covariance and a common dispersion parameter. Neither identifies service substitution. See [instructor guide and worked exercises](docs/instructor_guide.md).

## Survey inference

Keep PERWT23F, VARSTR, and VARPSU. Code scales weights by their domain mean, computes the likelihood bread and person score contributions, aggregates scores to PSUs within strata, and uses the with-replacement stratified-PSU sandwich. PSUs outside a model domain remain in the variance frame with zero domain scores. Intervals use a t reference with 262 PSUs minus 105 strata = 157 degrees of freedom. The code stops on singleton strata rather than silently choosing a remedy. This is an analyst implementation of standard design-based score linearization, not AHRQ-provided replicate weights; it has not been independently benchmarked against SAS, Stata, or R survey estimation (Lumley, 2004).

The stable-year restriction selects a subpopulation and is not a MEPS nonresponse adjustment. Weighted complete-domain estimates should not be described as representing every U.S. adult. Annual insurance and health variables may be jointly determined with utilization. Regression adjustment does not establish causality.

## Verification

Five network-free extraction tests cover true zero users, negative income, unknown dates, annual/event mismatch, incomplete periods, and reserved codes. Integration validation checks unique keys, integer support, annual/monthly reconciliation, likelihood agreement with SciPy, the shared-gamma aggregate distribution, and optimizer status. Numerical convergence is not evidence of substantive model fit.

Raw ZIPs, pickle scratch files, and derived microdata are excluded from the published source directory. Build them locally. `results/` contains aggregate teaching results and reproducibility receipts. See [references](docs/references.md) and [license](LICENSE).
