import sys
from pathlib import Path
import unittest
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from generate_data import generate
from pricing import prepare,fit_model,predict,recommend,contribution,CUTOFF

class PricingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=generate()
        d=prepare(cls.raw)
        cls.g=d[(d.sku=="CF-001")&(d.marketplace=="Marketplace A")&(d.stockout==0)]
        cls.train=cls.g[cls.g.date<CUTOFF]
        cls.test=cls.g[cls.g.date>=CUTOFF]
        cls.model,cls.smear=fit_model(cls.train)
    def test_grain_and_bounds(self):
        self.assertEqual(len(self.raw),5840)
        self.assertFalse(self.raw.duplicated(["date","sku","marketplace"]).any())
        self.assertTrue((self.raw.units_sold<=self.raw.available_units).all())
        self.assertTrue((self.raw.price>0).all())
    def test_determinism(self):
        pd.testing.assert_frame_equal(self.raw,generate())
    def test_temporal_split_and_predictions(self):
        self.assertLess(self.train.date.max(),self.test.date.min())
        self.assertLess(self.model.coef_[0],0)
        self.assertTrue(np.isfinite(predict(self.model,self.smear,self.test)).all())
    def test_economic_identity(self):
        self.assertAlmostEqual(contribution(100,10,.2,30,5,5),400)
    def test_optimization_guardrail(self):
        ctx=self.test[(self.test.price>=self.train.price.min())&(self.test.price<=self.train.price.max())].tail(1)
        rec,curve=recommend(self.model,self.smear,self.train,ctx)
        self.assertGreaterEqual(rec["recommended_price"],rec["price_floor"])
        self.assertLessEqual(rec["recommended_price"],rec["price_ceiling"])
        self.assertGreaterEqual(rec["scenario_contribution"]+1e-7,rec["base_contribution"])
        self.assertAlmostEqual(rec["scenario_contribution"],curve.contribution.max())
    def test_outside_support(self):
        ctx=self.test.tail(1).copy()
        ctx["price"]=self.train.price.max()*2
        self.assertIsNone(recommend(self.model,self.smear,self.train,ctx))
if __name__=="__main__": unittest.main()
