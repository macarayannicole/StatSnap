import io
import unittest
from contextlib import redirect_stdout

from statistical_analysis_library import Dataset, StatisticalSummary

SCORES = [85, 90, 78, 92, 88, 76, 95, 85, 89, 85]


class TestStatisticalSummary(unittest.TestCase):
    def test_summarize_structure(self):
        s = StatisticalSummary(SCORES).summarize()
        self.assertEqual(s["count"], 10)
        self.assertEqual(s["minimum"], 76)
        self.assertEqual(s["maximum"], 95)
        self.assertAlmostEqual(s["central_tendency"]["mean"], 86.3)
        self.assertEqual(s["central_tendency"]["median"], 86.5)
        self.assertEqual(s["central_tendency"]["mode"], [85])
        self.assertEqual(s["variability"]["range"], 19)
        self.assertEqual(s["distribution"]["quartiles"], {"Q1": 85, "Q2": 86.5, "Q3": 90})
        self.assertEqual(s["distribution"]["frequency"][85], 3)

    def test_accepts_dataset(self):
        self.assertEqual(StatisticalSummary(Dataset(SCORES)).summarize()["count"], 10)

    def test_sample_flag(self):
        pop = StatisticalSummary(SCORES).summarize()["variability"]["variance"]
        smp = StatisticalSummary(SCORES, sample=True).summarize()["variability"]["variance"]
        self.assertAlmostEqual(smp, pop * 10 / 9)

    def test_invalid_data(self):
        with self.assertRaises(ValueError):
            StatisticalSummary([])
        with self.assertRaises(TypeError):
            StatisticalSummary(["a", "b"])

    def test_single_value(self):
        s = StatisticalSummary([5]).summarize()
        self.assertIsNone(s["distribution"]["quartiles"])
        self.assertIn("need at least 2", StatisticalSummary([5]).report_text())

    def test_no_mode(self):
        self.assertIn("no value repeats", StatisticalSummary([1, 2, 3]).report_text())

    def test_report_text_and_display(self):
        summary = StatisticalSummary(SCORES)
        text = summary.report_text()
        self.assertIsInstance(text, str)
        for part in ("STATSNAP SUMMARY REPORT", "Mean   : 86.30", "Q1", "Frequency"):
            self.assertIn(part, text)
        buf = io.StringIO()
        with redirect_stdout(buf):
            summary.display_report()
        self.assertEqual(buf.getvalue().strip(), text)


class TestInterpretation(unittest.TestCase):
    def test_each_shape(self):
        for data, word in (
            ([1, 1, 1, 2, 10], "Right-skewed"),
            ([1, 9, 10, 10, 10], "Left-skewed"),
            ([1, 2, 3, 4, 5], "symmetric"),
            ([4], "Not enough"),
        ):
            self.assertIn(word, StatisticalSummary(data).interpret()[0])


if __name__ == "__main__":
    unittest.main()
