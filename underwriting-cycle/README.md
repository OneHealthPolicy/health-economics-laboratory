# Insurance Pricing and Underwriting Cycle Laboratory — v0.1

Opening module: **How Much Should the Health Plan Charge Next Year?**

Live laboratory: https://onehealthpolicy.github.io/health-economics-laboratory/underwriting-cycle/

OHP WordPress teaching page: draft page ID 114, parent Health Economics Laboratory (ID 9).

## Implemented

Seven guided stages; prediction and explanation prompts; month inspection; three SVG charts; causal connection selection; independent exploration; matched no-shock comparisons; CSV export; learning-record JSON export; expandable equations, parameter dictionary, limitations, APA references, and classroom activities. No external JavaScript dependencies or server-side collection of learner responses.

The model uses 12 renewal cohorts, synthetic incurred costs, a separate claims payment schedule, delayed cost information, exponential forecast adjustment, an advance quote cutoff, 12-month rate guarantees, and reconciled cash/liability/surplus accounting. All numerical parameters are synthetic. Demand, selection, investment income, and capital-market feedback are not implemented. The opening shock experiment is an impulse response, not proof of a recurrent cycle. Coverage, legal entity, and risk sharing are reserved as distinct dimensions in future modules.

## Validation

Run `node underwriting-cycle/verify.cjs` and `node underwriting-cycle/verify-ui.cjs` from the repository root.

Model checks: no-shock equilibrium; shock loss; cash minus unpaid claims equals surplus; cumulative result reconciliation; information and quote timing without future information; event exclusion; discount inadequacy; renewal rate locking.

Interface checks: inline script execution; prediction gate; seven-stage transitions; chart markup; monthly table; assumptions reset; back and exploration navigation. The DOM harness does not test browser rendering or layout. Browser-based desktop/mobile verification remains outstanding because no working browser was available during implementation.

The accompanying `wordpress-page.html` contains editable Gutenberg blocks. It contains no executable scripts; WordPress links to the GitHub Pages application.
