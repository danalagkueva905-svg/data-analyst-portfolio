import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from analysis import *
class TestAssortment(unittest.TestCase):
    def test_shares(self):
        r=classify(data());self.assertAlmostEqual(r.revenue_share.sum(),1);self.assertTrue(r.sku.is_unique)
    def test_abc_rank(self):
        r=classify(data());self.assertEqual(r.abc.iloc[0],"A");self.assertTrue(r.revenue.is_monotonic_decreasing)
if __name__=="__main__":unittest.main()
