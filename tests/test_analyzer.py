"""Tests for the abstract StatisticalAnalyzer base class."""

import unittest
from abc import ABC

from statistical_analysis_library import Dataset, StatisticalAnalyzer


class SimpleAnalyzer(StatisticalAnalyzer):
    """Minimal concrete subclass used only for testing."""

    def analyze(self):
        data = self.dataset.get_data()
        return {"count": len(data), "total": sum(data)}


class TestStatisticalAnalyzer(unittest.TestCase):
    def test_is_an_abstract_base_class(self):
        self.assertTrue(issubclass(StatisticalAnalyzer, ABC))

    def test_cannot_be_instantiated_directly(self):
        with self.assertRaises(TypeError):
            StatisticalAnalyzer([1, 2, 3])

    def test_subclass_without_analyze_cannot_be_created(self):
        class Incomplete(StatisticalAnalyzer):
            pass

        with self.assertRaises(TypeError):
            Incomplete([1, 2, 3])

    def test_analyze_is_declared_abstract(self):
        self.assertIn("analyze", StatisticalAnalyzer.__abstractmethods__)

    def test_subclass_with_analyze_works(self):
        self.assertEqual(SimpleAnalyzer([1, 2, 3]).analyze(), {"count": 3, "total": 6})

    def test_accepts_dataset_object_and_keeps_it(self):
        dataset = Dataset([4, 5])
        analyzer = SimpleAnalyzer(dataset)
        self.assertIs(analyzer.dataset, dataset)

    def test_wraps_plain_list_in_dataset(self):
        analyzer = SimpleAnalyzer([4, 5])
        self.assertIsInstance(analyzer.dataset, Dataset)
        self.assertEqual(analyzer.dataset.get_data(), [4, 5])

    def test_accepts_tuple(self):
        self.assertEqual(SimpleAnalyzer((1, 2)).dataset.get_data(), [1, 2])

    def test_empty_list_rejected(self):
        with self.assertRaises(ValueError):
            SimpleAnalyzer([])

    def test_empty_dataset_object_rejected(self):
        with self.assertRaises(ValueError):
            SimpleAnalyzer(Dataset())

    def test_non_numeric_values_rejected(self):
        with self.assertRaises(TypeError):
            SimpleAnalyzer([1, "two"])

    def test_non_iterable_rejected(self):
        with self.assertRaises(TypeError):
            SimpleAnalyzer(42)

    def test_dataset_property_is_read_only(self):
        analyzer = SimpleAnalyzer([1, 2])
        with self.assertRaises(AttributeError):
            analyzer.dataset = Dataset([9])

    def test_analyzers_can_share_one_dataset(self):
        dataset = Dataset([1, 2, 3])
        first, second = SimpleAnalyzer(dataset), SimpleAnalyzer(dataset)
        self.assertIs(first.dataset, second.dataset)

    def test_analyze_does_not_change_the_data(self):
        dataset = Dataset([3, 1, 2])
        SimpleAnalyzer(dataset).analyze()
        self.assertEqual(dataset.get_data(), [3, 1, 2])


if __name__ == "__main__":
    unittest.main()
