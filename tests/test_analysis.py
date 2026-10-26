import unittest
import numpy as np
import pandas as pd
from pandas.testing import assert_frame_equal
from utils.analysis import (
    valid_ratings, correlation_analysis, issue_frequency_by_location,
    satisfaction_by_device, regression_analysis,
)


class AnalysisTests(unittest.TestCase):
    def frame(self):
        pairs = [(a, b) for a in (1, 2) for b in (1, 2)] * 2
        return pd.DataFrame({
            "speed_rating": [a for a,b in pairs],
            "reliability_rating": [b for a,b in pairs],
            "satisfaction_rating": [a+b-1 for a,b in pairs],
            "location": ["Main"]*8, "device_type": ["Laptop"]*8,
            "issue_frequency": ["Often", "Always", "Never", "Rarely"]*2,
        })

    def test_correlations_pair_counts_and_no_mutation(self):
        frame = self.frame()
        frame.loc[0, "speed_rating"] = np.nan
        before = frame.copy(deep=True)
        matrix, n = correlation_analysis(frame)
        expected = frame[["speed_rating", "reliability_rating", "satisfaction_rating"]].corr(min_periods=3)
        assert_frame_equal(matrix, expected)
        self.assertEqual(n.loc["speed_rating", "satisfaction_rating"], 7)
        self.assertEqual(n.loc["reliability_rating", "satisfaction_rating"], 8)
        assert_frame_equal(frame, before)

    def test_invalid_ratings_not_imputed(self):
        frame = self.frame().astype({"speed_rating": object})
        frame.loc[:3, "speed_rating"] = ["bad", 0, 6, 2.5]
        self.assertEqual(valid_ratings(frame).speed_rating.isna().sum(), 4)
        self.assertEqual(regression_analysis(frame)["n"], 4)
        self.assertFalse(regression_analysis(frame)["ok"])

    def test_frequencies_use_known_denominator_and_all_categories(self):
        frame = self.frame()
        frame.loc[0, "issue_frequency"] = None
        frame.loc[1, "issue_frequency"] = "unexpected"
        result = issue_frequency_by_location(frame)
        self.assertEqual(len(result), 5)
        self.assertTrue(result.n.eq(6).all())
        self.assertTrue(result.excluded.eq(2).all())
        self.assertAlmostEqual(result.percentage.sum(), 100)
        self.assertEqual(result.loc[result.frequency.eq("Sometimes"), "count"].iloc[0], 0)
        frame["issue_frequency"] = None
        self.assertTrue(issue_frequency_by_location(frame).percentage.isna().all())

    def test_device_samples_exclude_missing_rating_only_from_mean(self):
        frame = self.frame()
        frame.loc[0, "satisfaction_rating"] = np.nan
        result = satisfaction_by_device(frame).iloc[0]
        self.assertEqual(result.responses, 8)
        self.assertEqual(result.n, 7)
        self.assertAlmostEqual(result['mean'], frame.satisfaction_rating.mean())

    def test_known_regression_coefficients_and_sample(self):
        frame = self.frame()
        before = frame.copy(deep=True)
        model = regression_analysis(frame)
        self.assertTrue(model["ok"])
        np.testing.assert_allclose(model["coefficients"], [-1, 1, 1], atol=1e-12)
        self.assertAlmostEqual(model["r_squared"], 1)
        self.assertEqual(model["n"], 8)
        self.assertEqual(model["excluded"], 0)
        assert_frame_equal(frame, before)

    def test_empty_small_constant_and_collinear(self):
        frame = self.frame()
        empty = frame.iloc[:0]
        corr, counts = correlation_analysis(empty)
        self.assertTrue(corr.isna().all().all())
        self.assertEqual(counts.to_numpy().sum(), 0)
        self.assertTrue(issue_frequency_by_location(empty).empty)
        self.assertTrue(satisfaction_by_device(empty).empty)
        self.assertFalse(regression_analysis(empty)["ok"])
        self.assertFalse(regression_analysis(frame.iloc[:5])["ok"])
        frame["reliability_rating"] = frame.speed_rating
        self.assertFalse(regression_analysis(frame)["ok"])
        frame = self.frame()
        frame["satisfaction_rating"] = 3
        self.assertFalse(regression_analysis(frame)["ok"])
        corr, _ = correlation_analysis(frame)
        self.assertTrue(corr.satisfaction_rating.isna().all())


if __name__ == "__main__":
    unittest.main()
