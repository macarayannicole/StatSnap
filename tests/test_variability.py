import statistics
import unittest

from statistical_analysis_library import Variability


class TestVariability(unittest.TestCase):
    DATA = [2, 4, 4, 4, 5, 5, 7, 9]

    def test_range(self):
        self.assertEqual(Variability(self.DATA).data_range(), 7)

    def test_population_variance_and_std(self):
        analyzer = Variability(self.DATA)
        self.assertAlmostEqual(analyzer.variance(), 4)
        self.assertAlmostEqual(analyzer.standard_deviation(), 2)

    def test_sample_variance_and_std(self):
        analyzer = Variability(self.DATA, sample=True)
        self.assertAlmostEqual(analyzer.variance(), 32 / 7)
        self.assertAlmostEqual(analyzer.standard_deviation(), (32 / 7) ** 0.5)

    def test_per_call_override(self):
        analyzer = Variability(self.DATA)
        self.assertAlmostEqual(analyzer.variance(sample=True), 32 / 7)

    def test_matches_statistics_module(self):
        data = [1.5, 3, 8, 8, 12, -4]
        analyzer = Variability(data)
        self.assertAlmostEqual(analyzer.variance(), statistics.pvariance(data))
        self.assertAlmostEqual(analyzer.variance(sample=True), statistics.variance(data))
        self.assertAlmostEqual(analyzer.standard_deviation(), statistics.pstdev(data))
        self.assertAlmostEqual(
            analyzer.standard_deviation(sample=True), statistics.stdev(data)
        )

    def test_single_value_population(self):
        analyzer = Variability([5])
        self.assertEqual(analyzer.data_range(), 0)
        self.assertEqual(analyzer.variance(), 0)

    def test_single_value_sample_rejected(self):
        with self.assertRaises(ValueError):
            Variability([5], sample=True).variance()

    def test_identical_values_have_no_spread(self):
        self.assertEqual(Variability([4, 4, 4]).standard_deviation(), 0)

    def test_analyze_keys(self):
        result = Variability(self.DATA).analyze()
        self.assertEqual(set(result), {
            "range", "variance", "standard_deviation", "interquartile_range",
            "mean_absolute_deviation", "median_absolute_deviation",
            "standard_error", "coefficient_of_variation",
        })

    def test_robust_and_relative_spread(self):
        analyzer = Variability(self.DATA)
        self.assertAlmostEqual(analyzer.mean_absolute_deviation(), 1.5)
        self.assertAlmostEqual(analyzer.median_absolute_deviation(), 0.5)
        self.assertAlmostEqual(analyzer.coefficient_of_variation(), 0.4)
        self.assertAlmostEqual(analyzer.z_scores()[0], -1.5)
        self.assertIsNone(Variability([-1, 1]).coefficient_of_variation())


if __name__ == "__main__":
    unittest.main()


