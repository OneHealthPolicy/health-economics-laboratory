"""Weighted count likelihoods with stratified PSU score-sandwich variance."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import scipy
from scipy.optimize import minimize
from scipy.special import gammaln,expit
from scipy.stats import t
from statsmodels.tools.numdiff import approx_fprime,approx_hess
ROOT=Path(__file__).resolve().parents[1]
TERMS=['intercept','age_decade','female','health','income_ratio','insured']
def design(d):return np.column_stack([np.ones(len(d)),d.age/10,d.female,d.health,d.income_ratio,d.insured])
def likelihood(kind,y,X):
    def ll(b):
        if kind=='shared_gamma':
            B=b[:-1].reshape(2,X.shape[1]);eta=X@B.T;mu=np.exp(eta);r=np.exp(-b[-1]);s=y.sum(axis=1)
            return gammaln(r+s)-gammaln(r)+r*np.log(r)-(r+s)*np.log(r+mu.sum(axis=1))+(y*eta-gammaln(y+1)).sum(axis=1)
        eta=X@b[:X.shape[1]];mu=np.exp(eta)
        if kind=='poisson':return y*eta-mu-gammaln(y+1)
        if kind=='nb2':
            r=np.exp(-b[-1]);return gammaln(y+r)-gammaln(r)-gammaln(y+1)+r*(np.log(r)-np.log(r+mu))+y*(eta-np.log(r+mu))
        if kind in ['binomial','logit']:
            n=12 if kind=='binomial' else 1
            return gammaln(n+1)-gammaln(y+1)-gammaln(n-y+1)+y*eta-n*np.logaddexp(0,eta)
        if kind=='truncated_poisson':return y*eta-mu-gammaln(y+1)-np.log(-np.expm1(-mu))
        raise ValueError(kind)
    return ll

def sandwich(ll,b,w,domain,frame):
    scores=approx_fprime(b,ll,epsilon=1e-5)*w[:,None]
    h=-approx_hess(b,lambda v: np.dot(w,ll(v)),epsilon=1e-4)
    z=pd.DataFrame(scores,index=domain.index)
    z['stratum']=domain.stratum;z['psu']=domain.psu
    u=z.groupby(['stratum','psu']).sum().reindex(frame,fill_value=0)
    meat=np.zeros_like(h);df=0
    for _,g in u.groupby(level=0):
        k=len(g)
        if k<2:raise ValueError('Singleton stratum requires a documented variance policy')
        v=g.to_numpy();v-=v.mean(axis=0);meat+=k/(k-1)*v.T@v;df+=k-1
    hi=np.linalg.inv(h);cov=hi@meat@hi
    assert np.linalg.eigvalsh(h).min()>0,'Nonpositive likelihood curvature'
    return cov,df,scores,h

def main():
    all_d=pd.read_csv(ROOT/'data/person_2023.csv');base=all_d[all_d.positive_weight]
    frame=pd.MultiIndex.from_frame(base[['stratum','psu']].drop_duplicates())
    d=all_d[all_d.annual_eligible].copy();X=design(d)
    rows=[];status=[];fits={};desc=[]
    for outcome in ['office','emergency','inpatient','prescriptions','outpatient']:
        q=d[outcome].notna();v=d.loc[q,outcome];w=d.loc[q,'weight'];mean=np.average(v,weights=w)
        desc.append(dict(outcome=outcome,n=len(v),weighted_mean=mean,weighted_variance=np.average((v-mean)**2,weights=w),weighted_zero_share=np.average(v.eq(0),weights=w)))
    pd.DataFrame(desc).to_csv(ROOT/'results/descriptives.csv',index=False)
    specs=[('binomial_months','binomial','months_with_office'),('poisson_office','poisson','office'),('nb2_office','nb2','office'),('poisson_emergency','poisson','emergency'),('poisson_inpatient','poisson','inpatient'),('hurdle_any','logit','office'),('hurdle_positive','truncated_poisson','office'),('joint_office_emergency','shared_gamma',None)]
    for name,kind,outcome in specs:
        dd=d[d.monthly_eligible].copy() if kind=='binomial' else d.copy()
        if kind=='truncated_poisson':dd=dd[dd.office>0].copy()
        if kind=='shared_gamma':dd=dd.dropna(subset=['office','emergency']);y=dd[['office','emergency']].to_numpy()
        else:
            dd=dd.dropna(subset=[outcome]);y=dd[outcome].to_numpy()
            if kind=='logit':y=(y>0).astype(float)
        xx=design(dd);w=dd.weight.to_numpy();w=w/w.mean();ll=likelihood(kind,y,xx)
        b=np.zeros(xx.shape[1]);ym=np.average(y,weights=w,axis=0)
        if kind in ['logit','binomial']:
            p=ym/(12 if kind=='binomial' else 1);b[0]=np.log(p/(1-p))
        elif kind=='shared_gamma':
            b=np.r_[fits['poisson_office']['b'],fits['poisson_emergency']['b'],np.log(1.)]
        else:b[0]=np.log(max(ym,.01))
        if kind=='nb2':b=np.r_[fits['poisson_office']['b'],0.]
        objective=lambda b:-np.dot(w,ll(b))/len(w)
        opt=minimize(objective,b,method='BFGS',options={'gtol':2e-5,'maxiter':500})
        grad=approx_fprime(opt.x,objective,epsilon=1e-6)
        if not np.isfinite(opt.fun) or np.max(np.abs(grad))>1e-3:raise RuntimeError((name,opt.message,grad))
        cov,df,scores,h=sandwich(ll,opt.x,w,dd,frame);se=np.sqrt(np.diag(cov));crit=t.ppf(.975,df)
        labels=TERMS.copy()
        if kind=='shared_gamma':labels=[f'{s}:{v}' for s in ['office','emergency'] for v in TERMS]+['log_alpha']
        elif kind=='nb2':labels+=['log_alpha']
        for j,term in enumerate(labels):rows.append(dict(model=name,term=term,estimate=opt.x[j],design_se=se[j],lower=opt.x[j]-crit*se[j],upper=opt.x[j]+crit*se[j],exp_estimate=np.exp(opt.x[j]),n=len(dd),design_df=df))
        fits[name]=dict(b=opt.x,cov=cov,score=scores,h=h,index=dd.index,w=w)
        status.append(dict(model=name,n=len(dd),optimizer_success=bool(opt.success),message=str(opt.message),max_abs_mean_score=float(np.max(np.abs(grad))),design_df=df))
        print(name,len(dd),opt.success,flush=True)
    # Stack separate Poisson scores: jointly valid cross-equation inference, no shared-latent restriction.
    names=['poisson_office','poisson_emergency','poisson_inpatient'];idx=fits[names[0]]['index']
    assert all(idx.equals(fits[n]['index']) for n in names)
    from scipy.linalg import block_diag
    S=np.column_stack([fits[n]['score'] for n in names]);H=block_diag(*[fits[n]['h'] for n in names])
    z=pd.DataFrame(S,index=idx);z['stratum']=all_d.loc[idx,'stratum'];z['psu']=all_d.loc[idx,'psu']
    u=z.groupby(['stratum','psu']).sum().reindex(frame,fill_value=0);M=np.zeros_like(H)
    for _,g in u.groupby(level=0):
        v=g.to_numpy();v-=v.mean(axis=0);M+=len(g)/(len(g)-1)*v.T@v
    hi=np.linalg.inv(H);V=hi@M@hi;np.savetxt(ROOT/'results/stacked_poisson_covariance.csv',V,delimiter=',')
    contrast=np.zeros(len(V));contrast[5]=1;contrast[11]=-1
    b=np.concatenate([fits[n]['b'] for n in names]);delta=float(contrast@b);sd=float(np.sqrt(contrast@V@contrast))
    (ROOT/'results/cross_equation_test.json').write_text(json.dumps(dict(contrast='insured office coefficient minus insured emergency coefficient',estimate=delta,design_se=sd,t=delta/sd,p_two_sided=float(2*t.sf(abs(delta/sd),df)),design_df=df),indent=2))
    pd.DataFrame(rows).to_csv(ROOT/'results/coefficients.csv',index=False)
    (ROOT/'results/model_status.json').write_text(json.dumps(status,indent=2))
    (ROOT/'results/software.json').write_text(json.dumps(dict(python=__import__('sys').version,numpy=np.__version__,pandas=pd.__version__,scipy=scipy.__version__),indent=2))
if __name__=='__main__':main()
