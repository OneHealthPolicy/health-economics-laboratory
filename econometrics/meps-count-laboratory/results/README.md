# Executed teaching results

Rebuilt December 27, 2026. Genuine 2023 MEPS public-use data. All figures refer to the selected complete, stable-year adult teaching domain. These descriptive means are not adjusted to represent every U.S. adult.

Source persons: 18,919; office events: 135,096; model-domain adults: 14,141.

| Outcome | Weighted mean | Weighted variance | Zero share |
| --- | ---: | ---: | ---: |
| office | 7.337 | 174.890 | 26.4% |
| emergency | 0.206 | 0.432 | 85.8% |
| inpatient | 0.089 | 0.136 | 92.9% |
| prescriptions | 10.560 | 321.565 | 33.9% |
| outpatient | 1.068 | 17.237 | 73.1% |

The variance here is unconditional descriptive variation, not a conditional dispersion test.

| Model | Insured coefficient | Design SE | Exponentiated coefficient |
| --- | ---: | ---: | ---: |
| binomial_months | 1.4249 | 0.1378 | 4.157 |
| poisson_office | 1.3282 | 0.1799 | 3.774 |
| nb2_office | 1.3026 | 0.1893 | 3.679 |
| poisson_emergency | 0.8962 | 0.1342 | 2.450 |
| poisson_inpatient | 1.1475 | 0.2318 | 3.150 |
| hurdle_any | 1.7568 | 0.1050 | 5.794 |
| hurdle_positive | 0.5286 | 0.1624 | 1.696 |

Exponentiated logit/binomial coefficients are odds ratios. Exponentiated Poisson/NB coefficients are conditional expected-count ratios. The truncated Poisson coefficient applies to its base intensity, not directly to the positive conditional mean. Shared-gamma equation estimates, dispersion parameters, and confidence intervals are in coefficients.csv. All eight optimizer runs converged; fit and causal validity require separate assessment. Survey intervals use 157 design degrees of freedom.

The office-versus-emergency insured coefficient difference is 0.4320 (design SE 0.2141; two-sided p=0.0453). This is a descriptive cross-equation contrast.
