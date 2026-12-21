import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from analysis import *
class TestForecast(unittest.TestCase):
    def test_no_future_feature_leak(self):
        d=data();f,x=features(d);d.loc[d.date>"2025-06-01","units_sold"]*=5;g,y=features(d)
        pd.testing.assert_frame_equal(x[f.date<="2025-06-01"],y[g.date<="2025-06-01"])
    def test_output_guardrails(self):
        d=pd.read_csv(OUT/"replenishment.csv");self.assertTrue((d.order_qty>=0).all());self.assertTrue((d.order_qty%d.pack_size==0).all())
if __name__=="__main__":unittest.main()
