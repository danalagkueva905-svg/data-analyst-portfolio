import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from analysis import *
class TestExperiment(unittest.TestCase):
    def test_pair_balance(self):
        e=simulate(data());self.assertEqual(len(e),896)
        self.assertTrue((e.groupby("pair").treatment.agg(["sum","count"])==[1,2]).all().all())
    def test_effect_reproducible(self):
        e=simulate(data());r,_,_=evaluate(e);s,_,_=evaluate(e);pd.testing.assert_frame_equal(r,s);self.assertTrue(0<=r.p_value.iloc[0]<=1)
if __name__=="__main__":unittest.main()
