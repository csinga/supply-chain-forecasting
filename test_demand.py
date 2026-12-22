import json
from pathlib import Path
import unittest

import demand as model


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads(Path(__file__).with_name('example.json').read_text(encoding="utf-8"))

    def test_periodic(self):
        y=[3,5,2,9,4,7,7]*12
        r=model.analyze(dict(self.sample,daily={"p":y}))["p"]
        self.assertEqual(r["validation_mae"],0)
        self.assertEqual(r["buffer"],0)

    def test_last_window_excluded(self):
        original=model.analyze(self.sample)["A"]
        self.sample["daily"]["A"][-1]+=500
        revised=model.analyze(self.sample)["A"]
        for k in ("method","validation_mae","test_forecast","buffer"):
            self.assertEqual(original[k],revised[k])

    def test_short(self):
        with self.assertRaises(ValueError):
            model.analyze(dict(self.sample,daily={"item":[1,3]}))


if __name__ == "__main__":
    unittest.main()
