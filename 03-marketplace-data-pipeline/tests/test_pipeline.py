import sys,sqlite3,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from pipeline import extract,mock_api,read_source,validate,load
class TestPipeline(unittest.TestCase):
    def test_pagination_and_idempotency(self):
        rows=read_source()[:1100]
        with mock_api(rows) as url: extracted=extract(url,173)
        self.assertEqual(extracted,rows)
        with sqlite3.connect(":memory:") as c:
            self.assertEqual(load(c,extracted),load(c,extracted))
    def test_duplicate(self):
        row=read_source()[0]
        with self.assertRaises(ValueError):validate([row,row])
    def test_reconciliation(self):
        row=read_source()[0].copy();row["contribution"]="999"
        with self.assertRaises(ValueError):validate([row])
if __name__=="__main__":unittest.main()
