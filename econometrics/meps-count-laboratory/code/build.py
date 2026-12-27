"""Rebuild real MEPS 2023 teaching extracts. Run from laboratory root."""
from pathlib import Path
import hashlib, io, json, zipfile
import numpy as np
import pandas as pd
import requests
ROOT=Path(__file__).resolve().parents[1]
def load(puf):
    p=ROOT/'raw'/f'{puf}dta.zip';p.parent.mkdir(exist_ok=True)
    url=f'https://meps.ahrq.gov/mepsweb/data_files/pufs/{puf}/{puf}dta.zip'
    if not p.exists():
        r=requests.get(url,timeout=120);r.raise_for_status();p.write_bytes(r.content)
    z=zipfile.ZipFile(p);name=next(n for n in z.namelist() if n.lower().endswith('.dta'))
    return pd.read_stata(z.open(name),convert_categoricals=False),dict(puf=puf,url=url,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def main():
    
    for folder in ['raw','data','results','docs']:(ROOT/folder).mkdir(parents=True,exist_ok=True)
    a,ma=load('h251');e,me=load('h248g');out=ROOT/'data'
    assert not a.DUPERSID.duplicated().any();assert not e.EVNTIDX.duplicated().any()
    d=pd.DataFrame({'person_id':'MEPS_'+a.DUPERSID.astype(str),'year':2023})
    mapping={'weight':'PERWT23F','stratum':'VARSTR','psu':'VARPSU','panel':'PANEL','age':'AGE31X','health':'RTHLTH31','income_ratio':'POVLEV23','office':'OBTOTV23','emergency':'ERTOT23','inpatient':'IPDIS23','prescriptions':'RXTOT23','outpatient':'OPTOTV23'}
    for new,old in mapping.items():d[new]=pd.to_numeric(a[old]).astype(float)
    for c in ['age','office','emergency','inpatient','prescriptions','outpatient']:d.loc[d[c]<0,c]=np.nan
    d['health']=d.health.where(d.health.between(1,5));d['income_ratio']=d.income_ratio/100
    # POVLEV is an income measure: genuine negative income must not be blanked generically.
    d['female']=a.SEX.map({1:0.,2:1.});d['insured']=a.INSCOV23.map({1:1.,2:1.,3:0.})
    d['adult']=d.age.ge(18);d['positive_weight']=d.weight.gt(0)
    stable=np.ones(len(a),dtype=bool)
    for rd in ['31','42','53']:
        stable &= a['PSTATS'+rd].isin([11,13]) & a['INSCOP'+rd].eq(1)
    stable &= ((a.BEGRFY31<2023)|((a.BEGRFY31==2023)&(a.BEGRFM31==1))) & a.BEGRFY31.gt(0)
    stable &= a.ENDRFY23.eq(2023)&a.ENDRFM23.eq(12)
    d['stable_year']=stable
    d['core_complete']=d[['age','female','health','income_ratio','insured']].notna().all(axis=1)
    d['annual_eligible']=d.adult&d.positive_weight&d.stable_year&d.core_complete
    e['person_id']='MEPS_'+e.DUPERSID.astype(str)
    assert e.person_id.isin(d.person_id).all()
    valid=e.OBDATEYR.eq(2023)&e.OBDATEMM.between(1,12)
    total=e.groupby('person_id').size();unknown=e.loc[~valid].groupby('person_id').size()
    d['office_event_records']=d.person_id.map(total).fillna(0).astype(int)
    d['office_unknown_date']=d.person_id.map(unknown).fillna(0).astype(int)
    d['event_total_matches']=d.office_event_records.eq(d.office)
    d['monthly_eligible']=d.annual_eligible&d.event_total_matches&d.office_unknown_date.eq(0)
    # All persons retained. Monthly zeros are only asserted for the eligible domain.
    m=d.loc[d.index.repeat(12)].copy().reset_index(drop=True);m['month']=np.tile(np.arange(1,13),len(d))
    ct=e.loc[valid].groupby(['person_id','OBDATEMM']).size().rename('office_month_count').reset_index().rename(columns={'OBDATEMM':'month'})
    m=m.merge(ct,on=['person_id','month'],how='left',validate='one_to_one')
    m['office_month_count']=m.office_month_count.fillna(0).where(m.monthly_eligible)
    m['any_office_month']=m.office_month_count.gt(0).astype(float).where(m.monthly_eligible)
    sums=m.groupby('person_id').any_office_month.sum(min_count=1)
    d['months_with_office']=d.person_id.map(sums);d['trials']=12
    d.to_csv(out/'person_2023.csv',index=False);m.to_csv(out/'person_month_2023.csv.gz',index=False)
    joint=d.melt(id_vars=[c for c in d if c not in ['office','emergency','inpatient','prescriptions','outpatient']],value_vars=['office','emergency','inpatient','prescriptions','outpatient'],var_name='service',value_name='count')
    joint.to_csv(out/'person_service_2023.csv.gz',index=False)
    audit={'source_n':len(d),'event_n':len(e),'positive_weight_n':int(d.positive_weight.sum()),'adult_n':int(d.adult.sum()),'stable_year_n':int(d.stable_year.sum()),'annual_eligible_n':int(d.annual_eligible.sum()),'monthly_eligible_n':int(d.monthly_eligible.sum()),'event_total_mismatch_n':int((~d.event_total_matches).sum()),'unknown_event_date_n':int((~valid).sum()),'sources':[ma,me]}
    (ROOT/'results'/'build_audit.json').write_text(json.dumps(audit,indent=2))
    pd.DataFrame([{'field':new,'source':old} for new,old in mapping.items()]).to_csv(ROOT/'docs'/'source_crosswalk.csv',index=False)
    print(json.dumps(audit,indent=2))
if __name__=='__main__':main()
