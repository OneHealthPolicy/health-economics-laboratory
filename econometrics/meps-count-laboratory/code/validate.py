"""Integration checks on actual derived data, plus boundary likelihood checks."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import poisson,nbinom
from fit import likelihood
R=Path(__file__).resolve().parents[1]
d=pd.read_csv(R/'data/person_2023.csv');m=pd.read_csv(R/'data/person_month_2023.csv.gz');s=pd.read_csv(R/'data/person_service_2023.csv.gz')
assert not d.person_id.duplicated().any()
assert len(m)==12*len(d) and not m[['person_id','month']].duplicated().any()
assert len(s)==5*len(d) and not s[['person_id','service']].duplicated().any()
q=d.monthly_eligible
annual=m.groupby('person_id').office_month_count.sum(min_count=1)
assert np.allclose(d.loc[q,'person_id'].map(annual),d.loc[q,'office'])
assert m.loc[~m.monthly_eligible,'office_month_count'].isna().all()
assert d.loc[q,'months_with_office'].between(0,12).all()
for c in ['office','emergency','inpatient','prescriptions','outpatient']:
    v=d[c].dropna();assert (v>=0).all() and (v%1==0).all()
assert d.loc[d.annual_eligible,'weight'].gt(0).all()
# Validate custom likelihoods against scipy, including multivariate aggregate identity.
y=np.arange(8.);X=np.ones((8,1));mu=2.;alpha=.6;r=1/alpha
assert np.allclose(likelihood('poisson',y,X)(np.array([np.log(mu)])),poisson.logpmf(y,mu))
assert np.allclose(likelihood('nb2',y,X)(np.array([np.log(mu),np.log(alpha)])),nbinom.logpmf(y,r,r/(r+mu)))
assert np.allclose(likelihood('truncated_poisson',y[1:],X[1:])(np.array([np.log(mu)])),poisson.logpmf(y[1:],mu)-np.log1p(-np.exp(-mu)))
# Shared gamma joint total is NB; sum exact joint probabilities over allocations.
for total in range(8):
    yy=np.array([[j,total-j] for j in range(total+1)])
    p=np.exp(likelihood('shared_gamma',yy,np.ones((len(yy),1)))(np.array([np.log(2.),np.log(3.),np.log(alpha)]))).sum()
    assert np.isclose(p,nbinom.pmf(total,r,r/(r+5)))
status=json.loads((R/'results/model_status.json').read_text())
assert all(x['optimizer_success'] for x in status)
assert all(x['max_abs_mean_score']<.001 for x in status)
(R/'results/validation.json').write_text(json.dumps({'passed':True,'checks':['unique keys and expected row counts','annual/monthly reconciliation','ineligible months remain missing','nonnegative integer outcomes','binomial support','positive domain weights','Poisson/NB2/truncated likelihood comparison with scipy','shared gamma joint probability agrees with NB total','all model fits converge with small score']},indent=2))
print('All data integrity and likelihood checks passed.')
