import unittest
import prototype as p

class PrototypeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=p.generate()
        cls.series=cls.rows[:p.DAYS]
    def test_reproducible(self):
        self.assertEqual(self.rows,p.generate())
    def test_no_future_leakage(self):
        target=self.series[190]
        self.assertEqual(p.predict(self.series[:190],target),p.predict(self.series,target))
        altered=[dict(r,sales=999) if r['day']>=190 else r for r in self.series]
        self.assertEqual(p.predict(altered,target),p.predict(self.series[:190],target))
    def test_no_history(self):
        self.assertEqual(p.predict([],self.series[0]),(0.0,'manual_review_no_history'))
    def test_censored_fallback(self):
        rows=[dict(r,stockout=1) for r in self.series[:10]]
        self.assertEqual(p.predict(rows,self.series[10])[1],'manual_review_censored')
    def test_order_bounds_and_packs(self):
        for d in [0,0.5,10,1000]:
            q=p.recommend(d,3,pack=6,cap=119)
            self.assertGreaterEqual(q,0); self.assertLessEqual(q,119); self.assertEqual(q%6,0)
        self.assertEqual(p.recommend(1,100),0)
    def test_invalid_input(self):
        with self.assertRaises(ValueError): p.recommend(-1,1)
        with self.assertRaises(ValueError): p.recommend(1,1,pack=0)
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError): p.validate(self.series+[self.series[0]])
    def test_balances(self): p.validate(self.rows)
    def test_metrics_reconcile(self):
        detail,recs,m=p.analyse(self.rows)
        self.assertEqual(len(detail),40*10*28); self.assertEqual(len(recs),400)
        self.assertAlmostEqual(m['candidate_wape'],sum(abs(r['candidate']-r['actual']) for r in detail)/sum(r['actual'] for r in detail))

if __name__=='__main__': unittest.main(verbosity=2)
