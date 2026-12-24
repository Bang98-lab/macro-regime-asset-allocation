import unittest

import numpy as np
import pandas as pd

from saa import ASSETS, MONTHS, POLICY, analyze, optimize, validate


class TestSAA(unittest.TestCase):
    def setUp(self):
        self.r = pd.DataFrame(np.random.default_rng(42).normal(0, .03, (96, 5)),
                              index=MONTHS[1:].to_timestamp("M"), columns=ASSETS)

    def test_known_solution(self):
        variances = np.arange(1., 6.)
        expected = (1 / variances) / (1 / variances).sum()
        np.testing.assert_allclose(optimize(np.zeros(5), np.diag(variances)),
                                   expected, atol=1e-6)

    def test_window_and_missing(self):
        for data in [self.r.iloc[1:], self.r.shift(), self.r.shift(freq="31D")]:
            with self.assertRaises(ValueError):
                validate(data)

    def test_frontier_and_band(self):
        result = analyze(self.r).set_index(["period", "model"]).loc["full"]
        frontier = result.loc[result.index.str.startswith("frontier")]
        self.assertEqual(len(frontier), 11)
        self.assertTrue((np.diff(frontier.vol) >= -1e-8).all())
        self.assertTrue((np.diff(frontier["mean"]) >= -1e-8).all())
        self.assertLessEqual(result.loc["min_variance", "vol"], result.loc["policy", "vol"])
        self.assertTrue((abs(result.loc["band_5pp", ASSETS] - POLICY) <= .050001).all())

    def test_impossible_target(self):
        with self.assertRaises(ValueError):
            optimize(np.zeros(5), np.eye(5), floor=.1)
