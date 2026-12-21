import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from analysis import *
class TestEconomics(unittest.TestCase):
    def test_reconcile(self):
        d=data();r=summarize(d)
        self.assertAlmostEqual(r.contribution.sum(),d.revenue.sum()-d[COSTS].sum().sum(),places=4)
    def test_target_price(self):
        r=price_floor(data());np.testing.assert_allclose((r.target_margin_price*(1-r.fee_rate)-r.variable_cost_per_unit)/r.target_margin_price,.20)
if __name__=="__main__":unittest.main()
