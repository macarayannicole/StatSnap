import os
import tempfile
import unittest

from statistical_analysis_library.helpers import (
    format_number,
    mean_of,
    median_of_sorted,
    parse_numbers,
    percentile_of_sorted,
    read_csv_column,
    regularized_beta,
    t_critical_value,
)


class TestMedianOfSorted(unittest.TestCase):
    def test_odd_even_and_empty(self):
        self.assertEqual(median_of_sorted([1, 2, 3]), 2)
        self.assertEqual(median_of_sorted([1, 2, 3, 4]), 2.5)
        with self.assertRaises(ValueError):
            median_of_sorted([])


class TestParseNumbers(unittest.TestCase):
    def test_mixed_separators(self):
        self.assertEqual(parse_numbers("4, 8 15;16"), [4, 8, 15, 16])

    def test_floats_and_negatives(self):
        self.assertEqual(parse_numbers("1.5 -2"), [1.5, -2])

    def test_bad_token(self):
        with self.assertRaises(ValueError):
            parse_numbers("1 two 3")

    def test_non_string(self):
        with self.assertRaises(TypeError):
            parse_numbers([1, 2])
            

    def test_empty_text_gives_empty_list(self):
        self.assertEqual(parse_numbers("  "), [])


class TestReadCsvColumn(unittest.TestCase):
    def _write(self, text):
        handle = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False)
        handle.write(text)
        handle.close()
        self.addCleanup(os.remove, handle.name)
        return handle.name

    def test_by_name(self):
        path = self._write("name,score\nA,10\nB,20.5\n")
        self.assertEqual(read_csv_column(path, "score"), [10, 20.5])

    def test_by_index_skips_header(self):
        path = self._write("score\n1\n2\n")
        self.assertEqual(read_csv_column(path, 0), [1, 2])

    def test_by_index_without_header(self):
        path = self._write("1\n2\n3\n")
        self.assertEqual(read_csv_column(path), [1, 2, 3])

    def test_missing_column(self):
        path = self._write("a,b\n1,2\n")
        with self.assertRaises(KeyError):
            read_csv_column(path, "c")

    def test_bad_value(self):
        path = self._write("a\n1\nx\n")
        with self.assertRaises(ValueError):
            read_csv_column(path, "a")

    def test_empty_file(self):
        path = self._write("")
        with self.assertRaises(ValueError):
            read_csv_column(path)


class TestFormatNumber(unittest.TestCase):
    def test_format(self):
        self.assertEqual(format_number(3.14159), "3.14")
        self.assertEqual(format_number(2, 1), "2.0")


class TestStatisticsHelpers(unittest.TestCase):
    def test_mean_of(self):
        self.assertEqual(mean_of([1, 2, 3]), 2)

    def test_percentile(self):
        self.assertEqual(percentile_of_sorted([10, 20, 30, 40], 50), 25)
        for values, percent in (([], 50), ([1], 101)):
            with self.assertRaises(ValueError):
                percentile_of_sorted(values, percent)

    def test_regularized_beta(self):
        self.assertEqual(regularized_beta(0, 2, 3), 0)
        self.assertEqual(regularized_beta(1, 2, 3), 1)
        self.assertAlmostEqual(regularized_beta(0.3, 1, 1), 0.3)

    def test_t_critical_value(self):
        self.assertAlmostEqual(t_critical_value(0.95, 1), 12.7062047, places=5)
        self.assertAlmostEqual(t_critical_value(0.95, 10), 2.2281389, places=5)
        for confidence, df in ((0, 5), (0.95, 0)):
            with self.assertRaises(ValueError):
                t_critical_value(confidence, df)


if __name__ == "__main__":
    unittest.main()


