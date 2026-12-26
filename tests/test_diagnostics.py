import unittest
from diagnostics import (ASSETS, ORDER, DATES, analyze, block_check, sensitivity,
                         np, pd, chi2, ncx2)


class Diagnostics(unittest.TestCase):
    def setUp(self):
        self.labels = pd.DataFrame(dict(cutoff=DATES, target_month=DATES.to_period("M")+1,
                                        regime=ORDER*24))
        self.r = pd.DataFrame(np.random.default_rng(4).normal(0, .02, (96, 5)),
                              columns=ASSETS, index=self.labels.target_month.dt.to_timestamp())

    def test_mde(self):
        for _, _, mde in sensitivity(np.eye(3), .05):
            self.assertGreater(mde, 0)
        self.assertAlmostEqual(ncx2.sf(chi2.isf(.05, 3), 3, mde**2), .8)

    def test_alignment(self):
        self.labels.loc[0, "target_month"] += 1
        with self.assertRaises(ValueError):
            analyze(self.r, self.r, self.labels)

    def test_estimates(self):
        out = analyze(self.r, self.r, self.labels)
        a = self.r.iloc[::4]
        risk = out["risk_tests"].set_index("asset")
        self.assertAlmostEqual(risk.loc["ACWI-AGG", ORDER[0]], a.corr().iloc[0, 1])
        self.assertAlmostEqual(risk.loc["ACWI", ORDER[0]], a.ACWI.var(ddof=0))
        self.assertEqual(len(out["contrasts_pp"]), 30)
        self.assertTrue((out["tests"].holm >= out["tests"].p).all())
        self.assertAlmostEqual(out["means_pct"].iloc[10, 2], (a.ACWI-a.AGG).mean()*100)

    def test_blocks(self):
        x = pd.get_dummies(self.labels.regime, dtype=float)[ORDER].to_numpy()
        a = block_check(self.r, x, 3, 100)
        pd.testing.assert_frame_equal(a, block_check(self.r, x, 3, 100))
        self.assertEqual(len(a), 15)
