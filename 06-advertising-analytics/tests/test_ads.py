import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from analysis import *
class TestAds(unittest.TestCase):
    def test_funnel_identity(self):
        d=data();self.assertTrue((d.impressions>=d.clicks).all());self.assertTrue((d.clicks>=d.ad_orders).all());self.assertTrue((d.units_sold>=d.ad_orders).all())
    def test_ratios(self):
        r=aggregate(data());np.testing.assert_allclose(r.drr*r.roas,1);np.testing.assert_allclose(r.cpc/r.cr,r.cpa)
if __name__=="__main__":unittest.main()
