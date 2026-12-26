import unittest
import numpy as np
import pandas as pd

from regime_test import ASSETS, DATES, ORDER, compare


class TestH1(unittest.TestCase):
    def setUp(self):
        idx = DATES.to_period("M") + 1
        self.labels = pd.Series(ORDER * 24, index=idx)
        self.r = pd.DataFrame(np.random.default_rng(3).normal(0, .03, (96, 5)),
                              index=idx.to_timestamp("M"), columns=ASSETS)

    def test_means_and_holm(self):
        x = compare(self.r, self.labels)
        self.assertTrue((x.holm >= x.p).all())
        self.assertTrue((x.holm <= 1).all())
        expected = self.r.groupby(self.labels.values).mean().loc[ORDER].T
        np.testing.assert_allclose(x.loc[x.lag == 3, ORDER], expected)

    def test_reject_shift(self):
        self.labels.index += 1
        with self.assertRaises(ValueError):
            compare(self.r, self.labels)
