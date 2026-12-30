import unittest
from monitor import analyze, events, report


class Metrics(unittest.TestCase):
    def setUp(self):
        self.data = {(b,s): values for b,s,*values in analyze(events())}

    def test_silence(self):
        total, failed, _, _, states = self.data["Atlas","Payment"]
        self.assertEqual((total,failed), (520,0))
        self.assertEqual(states.split(","), ["ok"]*15+["gap"]*8+["ok"]*37)

    def test_codes(self):
        _, failed, _, codes, states = self.data["Birch","Contract"]
        self.assertEqual(failed, 73)
        self.assertIn("503 x 57", codes)
        self.assertIn("400 x 16", codes)
        self.assertEqual(states.count("error"), 10)

    def test_latency(self):
        self.assertEqual(self.data["Cedar","Payment"][-1].count("slow"), 8)
        self.assertEqual(analyze(("A","B",0,200,i) for i in range(1,21))[0][4],19)

    def test_dashboard(self):
        self.assertEqual(report(analyze(events())).count("<i "), 360)
