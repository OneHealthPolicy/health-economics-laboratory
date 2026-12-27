# Instructor guide: one population, several count processes

The laboratory asks how resources, annual coverage, and measured health need are associated with utilization. Keep the same covariates across initial models so differences in likelihood assumptions are visible. The baseline vector is intercept, age in decades, source female indicator, earlier-round perceived health, poverty ratio and annual insured indicator. All results below are from actual 2023 MEPS extracts, not simulated observations. Framework and distributional interpretations follow Cameron and Trivedi (2013); sample and survey-design interpretation follow AHRQ (2025a, 2025b) and Lumley (2004).

## 1. Binomial outcomes need trials

Let B_it indicate any office visit in calendar month t, and K_i=sum_t B_it. The starting mean model is E(K_i|X_i)=12 expit(X_i beta). A literal binomial likelihood additionally assumes independent trials with the same probability conditional on X. Healthcare use may violate both restrictions because of seasonality and persistent illness. Teach the fitted coefficients as a grouped-binomial mean model with survey score-sandwich inference, not as proof of independent monthly decisions. Dependence within person is contained within the person score and subsequently within PSU aggregates. This protects variance against that dependence under the mean/design assumptions; it does not repair a wrong mean.

**Exercise.** Why is annual office-visit count not a count of successes out of 12 trials?

**Worked answer.** More than one visit can occur in a month, so annual visits can exceed 12. K instead counts months with at least one visit, is bounded by 12, and discards within-month intensity. The two outcomes answer different questions. With p=.25, the literal binomial mean is 3 and variance is 2.25, before any extra-binomial variation.

## 2. Poisson counts and quasi-likelihood

For annual service j, mu_ij=exp(X_i beta_j). Poisson specifies Var(Y_ij|X)=mu_ij. Poisson QMLE uses the same score X_i(Y_ij-mu_ij), but its consistency for beta depends on the conditional mean rather than equality of the variance and mean. The design sandwich replaces model-only variance. Unconditional variance greater than the unconditional mean alone does not prove conditional overdispersion.

**Exercise.** Interpret exp(beta_insured)=3.774 in the office model.

**Worked answer.** Conditional on the included covariates and model, the expected annual office count among people with any annual coverage is about 3.77 times the expected count among those uninsured all year in this selected teaching domain. This is an adjusted association. Coverage timing, illness selection, omitted factors, and reverse relationships prevent a causal insurance-effect interpretation.

## 3. Negative binomial

NB2 specifies Var(Y|X)=mu+alpha mu^2. The code estimates log(alpha), so alpha remains positive. It estimates beta jointly with alpha using weighted likelihood, then applies design score variance to both.

**Exercise.** For mu=5 and alpha=1.886, compare conditional variances.

**Worked answer.** Poisson gives 5; NB2 gives 5+1.886(25)=52.15. The executed office NB2 fit gives alpha approximately 1.886. That is a model parameter under this specification, not a universal property of MEPS utilization. Compare zero and tail predictions and conditional residuals before preferring this model.

## 4. Hurdle model

Let pi_i=Pr(Y_i>0|X)=expit(X gamma). Conditional on positive use, the count follows a zero-truncated Poisson with base parameter lambda_i=exp(X beta). Then E(Y|X)=pi_i lambda_i/[1-exp(-lambda_i)]. The positive-stage mean is not simply exp(X beta). The code estimates the stages separately and supplies each stage's design variance.

**Exercise.** Calculate the overall expected count for pi=.6 and lambda=2.

**Worked answer.** The positive conditional mean is 2/(1-exp(-2))=2.313; multiplying by .6 gives 1.388. A contrast in overall predicted utilization requires both stages. Version 1.0 does not report an overall marginal-effect standard error; derive it from jointly stacked stage scores or survey replication before reporting inferential results for that contrast.

## 5. Seemingly unrelated count equations

Separate weighted Poisson equations may share unmeasured person-level causes and survey clusters. Stack their scores and use one survey sandwich to preserve cross-equation covariance. The point estimates remain the separate equation estimates; no efficiency gain from estimating a joint likelihood is claimed. The output covariance orders office, emergency and inpatient equations, each with terms in the order listed above. The supplied contrast tests whether the insured coefficient differs between office and emergency use. It tests a difference in log expected-count ratios, not a difference in service volumes or insurance causal effects.

**Exercise.** Why is Cov(beta_office,beta_emergency) needed?

**Worked answer.** Var(beta_office-beta_emergency)=Var(beta_office)+Var(beta_emergency)-2Cov(beta_office,beta_emergency). Ignoring covariance gives an incorrect standard error when equations use the same people or correlated survey observations.

## 6. Joint multivariate count model

A distinct model specifies independent Poisson outcomes conditional on X and common U, with U~Gamma(shape=r,rate=r), r=1/alpha, E(U)=1. Let Y_ij|U,X~Poisson(U mu_ij) for office and emergency counts. Integrating U gives the person likelihood:

L_i = Gamma(r+s_i)/Gamma(r) * r^r / (r+sum_j mu_ij)^(r+s_i) * product_j[mu_ij^(y_ij)/y_ij!], where s_i=sum_j y_ij.

Its marginals are NB2 with common alpha, and Cov(Y_ij,Y_ik|X)=alpha mu_ij mu_ik. The code fits separate beta vectors and one log(alpha) through this actual joint likelihood. AHRQ's survey design is then incorporated in score variance.

**Exercise.** Can this model show negative conditional service dependence?

**Worked answer.** No. Its covariance is nonnegative by construction. Negative substitution relationships require a more flexible joint distribution or structural choice model and an identification strategy. Even positive fitted dependence can represent omitted need, not complementarity. The common alpha restriction is also strong: inspect each marginal before using the model for policy prediction.

## 7. Model criticism and identification

Compute weighted zero shares, means, and tails by held-out survey clusters; compare observed and predicted frequencies and calibration. Retain a common sample for likelihood comparisons. Weighted pseudo-likelihood AIC is not automatically ordinary independent-sample AIC, and this package does not supply such a selection rule. Do not compare likelihood values across the binomial-month and annual-count outcomes.

For zero inflation, students must define a plausible latent structural-zero process. A healthy person with no emergency visits this year is not necessarily incapable of emergency use. Many zeros alone do not identify a structural-zero class. A hurdle model can represent observed participation without claiming such a latent class.

For a causal extension, predefine the treatment, timing, comparison, estimand and identifying assumptions. Annual coverage categories are not randomized treatments. The baseline model does not evaluate prior authorization, ACO participation, or a policy change.

## 8. Connection to the SEM Laboratory and next extensions

The public-use person identifier, 2023 year and shared covariates allow within-MEPS linkage to the existing SEM exercise. The common health-needs construct could enter a generalized SEM with log links for multiple utilization outcomes. Do not merge duplicate person-service records into SEM without choosing the intended unit.

Later releases can add a beta-binomial or monthly mean model with month effects, zero-inflated NB, flexible multivariate Poisson-lognormal dependence, and the two-year HC-257 panel with LONGWT. None is implemented in version 1.0. A monthly file for one year is not a substitute for a verified longitudinal panel. Two-year work must verify outcome suffixes, person-time, ALL5RDS and weight requirements against that panel's documentation.

## Publication placement

Suggested OHP title: **MEPS Count Outcomes Laboratory: From Monthly Use to Related Count Processes**.

Suggested location: **Econometrics for Health Economists → MEPS Laboratories → Count Outcomes**.

Suggested introduction: “Use a common MEPS population to study months with healthcare use, annual visit counts, overdispersion, participation, and dependence across services. Download the Python source, rebuild the analytic files, and work through exercises with documented assumptions.”

The GitHub directory is the versioned source. Link it from the OHP lesson page and retain the separate SEM Laboratory. No WordPress page is created by these scripts.
