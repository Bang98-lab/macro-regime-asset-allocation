import unittest

import numpy as np
import pandas as pd

from forecast import CHANGE, LEVEL, MODELS, ETF, assemble, influence, score, walk


def sample():
    rng = np.random.default_rng(3)
    d = pd.DataFrame(rng.normal(size=(len(ETF), 4)), index=ETF, columns=CHANGE + LEVEL)
    d["y"] = .01 + .02*d[CHANGE[0]] - .03*d[CHANGE[1]]
    d["regime"] = "slowdown"
    return d


class ForecastTests(unittest.TestCase):
    def test_known_ols_and_identical_evaluation_dates(self):
        d = sample()
        out = walk(d, 60)
        self.assertEqual(len(out), 57)
        self.assertEqual(out.index[0], pd.Period("2013-04"))
        self.assertTrue(out.index.equals(walk(d.iloc[21:], 39).index))
        np.testing.assert_allclose(out.M1, out.y, atol=1e-14)
        np.testing.assert_allclose(out.M0, d.y.expanding().mean().shift().iloc[60:])
        self.assertAlmostEqual(score(out).loc["M1", "R2_OS"], 1.)

    def test_current_outcome_and_future_cannot_change_prediction(self):
        d = sample()
        before = walk(d, 60)
        d.loc[ETF[80]:, "y"] += .5
        d.loc[ETF[81]:, CHANGE + LEVEL] += 10
        after = walk(d, 60)
        pd.testing.assert_frame_equal(before.loc[:ETF[80], MODELS], after.loc[:ETF[80], MODELS])
        self.assertNotEqual(before.M0.loc[ETF[81]], after.M0.loc[ETF[81]])

    def test_unseen_regime_uses_prior_mean_only_once(self):
        d = sample()
        d.loc[ETF[60]:, "regime"] = "goldilocks"
        out = walk(d, 60)
        self.assertEqual(out.fallback.sum(), 1)
        self.assertEqual(out.M2.iloc[0], out.M0.iloc[0])
        self.assertEqual(out.M2.iloc[1], out.y.iloc[0])

    def test_cutoff_alignment(self):
        d = sample()
        rows = d.drop(columns="y").assign(target_month=ETF, observed_month=ETF-2,
                                          cutoff=(ETF-1).to_timestamp("M")).to_dict("records")
        assemble(rows, d.y, ETF)
        rows[0]["cutoff"] = ETF[0].to_timestamp("M")
        with self.assertRaises(ValueError):
            assemble(rows, d.y, ETF)

    def test_reject_bad_windows_missing_and_low_rank(self):
        d = sample()
        shifted = d.copy()
        shifted.index = ETF + 1
        for bad in (shifted, d.drop(ETF[12]), d.assign(y=np.nan),
                    d.assign(**{CHANGE[1]: d[CHANGE[0]]})):
            with self.assertRaises(ValueError):
                walk(bad, 60)

    def test_error_units_and_fixed_forecast_omission(self):
        out = walk(sample(), 60)
        out["M1"] = out.y + .02
        result = score(out)
        for metric in ("RMSE_pp", "MAE_pp"):
            self.assertAlmostEqual(result.loc["M1", metric], 2.)
        for t, value in influence(out).R2_OS_without_month.items():
            self.assertAlmostEqual(value, score(out.drop(t)).loc["M1", "R2_OS"])
        with self.assertRaises(ValueError):
            score(out.assign(M0=out.y))
