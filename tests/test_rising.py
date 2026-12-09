import unittest
import tempfile, os
from trend_radar.core import TrendItem
from trend_radar.rising import RisingDetector, HistoryStore

class TestRising(unittest.TestCase):
    def test_growth_basic(self):
        d = RisingDetector(rising_threshold=0.3)
        cur = [TrendItem(platform="hn", title="a", rank=1, heat=200, captured_at="t")]
        store = HistoryStore(path=os.path.join(tempfile.mkdtemp(), "h.json"))
        # pre-record half heat
        store.record([TrendItem(platform="hn", title="a", rank=1, heat=100, captured_at="t")])
        sigs = d.detect(cur, store)
        self.assertEqual(len(sigs), 1)
        self.assertTrue(sigs[0].is_rising)
        self.assertAlmostEqual(sigs[0].growth_rate, 1.0, places=2)

    def test_no_history(self):
        d = RisingDetector(rising_threshold=0.3)
        cur = [TrendItem(platform="hn", title="b", rank=1, heat=50, captured_at="t")]
        store = HistoryStore(path=os.path.join(tempfile.mkdtemp(), "h.json"))
        sigs = d.detect(cur, store)
        self.assertEqual(len(sigs), 1)
        # no history -> growth 1.0 (treated as new)
        self.assertTrue(sigs[0].is_rising)

    def test_not_rising(self):
        d = RisingDetector(rising_threshold=0.5)
        cur = [TrendItem(platform="hn", title="c", rank=1, heat=110, captured_at="t")]
        store = HistoryStore(path=os.path.join(tempfile.mkdtemp(), "h.json"))
        store.record([TrendItem(platform="hn", title="c", rank=1, heat=100, captured_at="t")])
        sigs = d.detect(cur, store)
        self.assertFalse(sigs[0].is_rising)

    def test_score_range(self):
        d = RisingDetector()
        cur = [TrendItem(platform="hn", title="d", rank=1, heat=1000, captured_at="t")]
        store = HistoryStore(path=os.path.join(tempfile.mkdtemp(), "h.json"))
        sigs = d.detect(cur, store)
        self.assertGreaterEqual(sigs[0].score, 0.0)
        self.assertLessEqual(sigs[0].score, 1.0)

if __name__ == "__main__":
    unittest.main()
