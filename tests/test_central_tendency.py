import statistics
import unittest

from statistical_analysis_library import CentralTendency, Dataset


class TestCentralTendency(unittest.TestCase):
    def test_mean(self):
        self.assertAlmostEqual(CentralTendency([2, 4, 4, 4, 5, 5, 7, 9]).mean(), 5)

    def test_median_odd(self):
        self.assertEqual(CentralTendency([9, 1, 5]).median(), 5)

    def test_median_even(self):
        self.assertEqual(CentralTendency([4, 1, 3, 2]).median(), 2.5)

    def test_mode_single(self):
        self.assertEqual(CentralTendency([1, 2, 2, 3]).mode(), [2])

    def test_mode_multiple(self):
        self.assertEqual(CentralTendency([1, 1, 2, 2, 3]).mode(), [1, 2])

    def test_mode_none(self):
        self.assertEqual(CentralTendency([1, 2, 3]).mode(), [])

    def test_single_value(self):
        analyzer = CentralTendency([7])
        self.assertEqual((analyzer.mean(), analyzer.median()), (7, 7))

    def test_negative_and_float_values(self):
        self.assertAlmostEqual(CentralTendency([-2, 0.5, 3.5]).mean(), 2 / 3)

    def test_matches_statistics_module(self):
        data = [12, 7, 3, 3, 19, 25, 7, 7, 1.5]
        analyzer = CentralTendency(data)
        self.assertAlmostEqual(analyzer.mean(), statistics.mean(data))
        self.assertAlmostEqual(analyzer.median(), statistics.median(data))
        self.assertEqual(analyzer.mode(), statistics.multimode(data))

    def test_analyze_keys(self):
        result = CentralTendency([1, 2, 2]).analyze()
        self.assertEqual(set(result), {
            "mean", "median", "mode", "geometric_mean", "harmonic_mean",
            "trimmed_mean", "confidence_interval",
        })

    def test_accepts_dataset_object(self):
        self.assertEqual(CentralTendency(Dataset([1, 2, 3])).median(), 2)

    def test_does_not_modify_data(self):
        dataset = Dataset([3, 1, 2])
        CentralTendency(dataset).median()
        self.assertEqual(dataset.get_data(), [3, 1, 2])

    def test_empty_dataset_object_rejected(self):
        with self.assertRaises(ValueError):
            CentralTendency(Dataset())


class TestCentralTendencyErrors(unittest.TestCase):
    def test_bad_weights(self):
        analyzer = CentralTendency([1, 2])
        for weights in ([1], [-1, 2], [0, 0]):
            with self.assertRaises(ValueError):
                analyzer.weighted_mean(weights)

    def test_bad_confidence(self):
        with self.assertRaises(ValueError):
            CentralTendency([1, 2]).confidence_interval(1)

    def test_harmonic_mean_needs_positive_values(self):
        self.assertIsNone(CentralTendency([-1, 2]).harmonic_mean())


if __name__ == "__main__":
    unittest.main()
