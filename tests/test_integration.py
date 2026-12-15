"""Checks that the classes work together as the UML diagram describes."""

import contextlib
import io
import unittest

from statistical_analysis_library import (
    CentralTendency,
    Dataset,
    Distribution,
    StatisticalAnalyzer,
    StatisticalSummary,
    Variability,
)

DATA = [2, 4, 4, 4, 5, 5, 7, 9]


class TestClassInteractions(unittest.TestCase):
    def test_base_class_is_abstract(self):
        with self.assertRaises(TypeError):
            StatisticalAnalyzer(Dataset(DATA))

    def test_subclass_without_analyze_cannot_be_created(self):
        class Incomplete(StatisticalAnalyzer):
            pass

        with self.assertRaises(TypeError):
            Incomplete(DATA)

    def test_inheritance(self):
        for cls in (CentralTendency, Variability, Distribution):
            self.assertTrue(issubclass(cls, StatisticalAnalyzer))

    def test_polymorphic_analyze_returns_dicts(self):
        for cls in (CentralTendency, Variability, Distribution):
            self.assertIsInstance(cls(DATA).analyze(), dict)

    def test_analyzers_can_share_one_dataset(self):
        dataset = Dataset(DATA)
        analyzers = [CentralTendency(dataset), Variability(dataset), Distribution(dataset)]
        self.assertTrue(all(a.dataset is dataset for a in analyzers))

    def test_plain_list_is_wrapped_in_dataset(self):
        self.assertIsInstance(CentralTendency(DATA).dataset, Dataset)

    def test_invalid_data_is_stopped_before_analysis(self):
        with self.assertRaises(TypeError):
            CentralTendency([1, "a"])


class TestStatisticalSummary(unittest.TestCase):
    def setUp(self):
        self.summary = StatisticalSummary(DATA)

    def test_summarize_matches_individual_analyzers(self):
        results = self.summary.summarize()
        self.assertEqual(results["count"], 8)
        self.assertEqual(results["central_tendency"], CentralTendency(DATA).analyze())
        self.assertEqual(results["variability"], Variability(DATA).analyze())
        self.assertEqual(results["distribution"], Distribution(DATA).analyze())

    def test_sample_option_is_passed_through(self):
        results = StatisticalSummary(DATA, sample=True).summarize()
        self.assertAlmostEqual(results["variability"]["variance"], 32 / 7)

    def test_report_text_contents(self):
        text = self.summary.report_text()
        for expected in ("Mean", "Median", "Mode", "Q1", "Q3", "Standard deviation"):
            self.assertIn(expected, text)
        self.assertIn("5.00", text)

    def test_report_says_no_mode(self):
        self.assertIn("No mode", StatisticalSummary([1, 2, 3]).report_text())

    def test_display_report_prints_the_report(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            self.summary.display_report()
        self.assertEqual(buffer.getvalue().strip(), self.summary.report_text())

    def test_empty_data_rejected(self):
        with self.assertRaises(ValueError):
            StatisticalSummary([])


if __name__ == "__main__":
    unittest.main()
