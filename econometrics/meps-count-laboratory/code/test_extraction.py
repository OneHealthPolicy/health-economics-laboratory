"""Network-free edge cases for the data builder."""
import contextlib,io,tempfile,unittest
from pathlib import Path
import pandas as pd
import build
class ExtractionTests(unittest.TestCase):
    def fixture(self):
        a=pd.DataFrame(dict(DUPERSID=['1','2','3'],PERWT23F=[1.,2.,3.],VARSTR=[1,1,1],VARPSU=[1,2,2],PANEL=[27,27,28],AGE31X=[40,50,60],RTHLTH31=[2,3,4],POVLEV23=[-10,200,300],OBTOTV23=[0,1,1],ERTOT23=[0,0,1],IPDIS23=[0,0,0],RXTOT23=[0,2,3],OPTOTV23=[0,0,0],SEX=[1,2,1],INSCOV23=[1,2,3],BEGRFY31=[2022,2023,2023],BEGRFM31=[8,1,1],ENDRFY23=[2023]*3,ENDRFM23=[12]*3))
        for rd in ['31','42','53']:a['PSTATS'+rd]=11;a['INSCOP'+rd]=1
        e=pd.DataFrame(dict(DUPERSID=['2','3'],EVNTIDX=['a','b'],OBDATEYR=[2023,2023],OBDATEMM=[2,3]))
        return a,e
    def run_build(self,a,e):
        oldroot,oldload=build.ROOT,build.load
        with tempfile.TemporaryDirectory() as tmp:
            try:
                build.ROOT=Path(tmp);build.load=lambda p:(a.copy() if p=='h251' else e.copy(),{'puf':p})
                with contextlib.redirect_stdout(io.StringIO()):build.main()
                return pd.read_csv(Path(tmp)/'data/person_2023.csv'),pd.read_csv(Path(tmp)/'data/person_month_2023.csv.gz')
            finally:build.ROOT,build.load=oldroot,oldload
    def test_zero_and_negative_income(self):
        d,m=self.run_build(*self.fixture());self.assertEqual(d.loc[0,'income_ratio'],-.1);self.assertEqual(d.loc[0,'months_with_office'],0);self.assertTrue(m.loc[m.person_id=='MEPS_1','office_month_count'].eq(0).all())
    def test_unknown_date_is_not_zero(self):
        a,e=self.fixture();e.loc[0,'OBDATEMM']=-8;d,m=self.run_build(a,e);self.assertFalse(d.loc[1,'monthly_eligible']);self.assertTrue(m.loc[m.person_id=='MEPS_2','office_month_count'].isna().all())
    def test_mismatch_excludes_monthly(self):
        a,e=self.fixture();a.loc[1,'OBTOTV23']=2;d,_=self.run_build(a,e);self.assertFalse(d.loc[1,'monthly_eligible']);self.assertTrue(d.loc[1,'annual_eligible'])
    def test_incomplete_period(self):
        a,e=self.fixture();a.loc[1,'PSTATS53']=31;d,_=self.run_build(a,e);self.assertFalse(d.loc[1,'annual_eligible'])
    def test_reserved_code(self):
        a,e=self.fixture();a.loc[1,'ERTOT23']=-8;a.loc[2,'RTHLTH31']=-7;d,_=self.run_build(a,e);self.assertTrue(pd.isna(d.loc[1,'emergency']));self.assertFalse(d.loc[2,'core_complete'])
if __name__=='__main__':unittest.main()
