import unittest
from strategy import ema, rsi, atr, paper_plan

class StrategyTests(unittest.TestCase):
    def test_flat(self):
        self.assertEqual(ema([1.1]*60,20),1.1)
        self.assertEqual(rsi([1.1]*60),50)
    def test_rising(self):
        self.assertEqual(rsi(list(range(60))),100)
    def test_risk(self):
        for side in (-1,1):
            p=paper_plan(100,1.1,side,0.001)
            loss=p["units"]*(abs(p["entry"]-p["stop"])+0.00015)
            gain=p["units"]*(abs(p["entry"]-p["target"])-0.00015)
            self.assertLessEqual(loss,1.000001)
            self.assertAlmostEqual(gain,2*loss)
    def test_atr(self):
        self.assertAlmostEqual(atr([{"high":1.101,"low":1.099,"close":1.1}]*60),0.002)

if __name__=="__main__":
    unittest.main()
