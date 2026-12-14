import unittest

from statistical_analysis_library import Dataset


class TestDataset(unittest.TestCase):
    def test_stores_and_returns_values(self):
        self.assertEqual(Dataset([3, 1, 2]).get_data(), [3, 1, 2])

    def test_accepts_tuple_and_floats(self):
        self.assertEqual(Dataset((1.5, 2)).get_data(), [1.5, 2])

    def test_get_data_returns_a_copy(self):
        dataset = Dataset([1, 2, 3])
        dataset.get_data().append(99)
        self.assertEqual(dataset.get_data(), [1, 2, 3])

    def test_input_list_changes_do_not_leak_in(self):
        original = [1, 2, 3]
        dataset = Dataset(original)
        original.append(4)
        self.assertEqual(len(dataset), 3)

    def test_load_data_replaces_old_values(self):
        dataset = Dataset([1, 2])
        dataset.load_data([7, 8, 9])
        self.assertEqual(dataset.get_data(), [7, 8, 9])

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            Dataset([])

    def test_non_numeric_rejected(self):
        with self.assertRaises(TypeError):
            Dataset([1, "2", 3])

    def test_boolean_rejected(self):
        with self.assertRaises(TypeError):
            Dataset([1, True])

    def test_string_input_rejected(self):
        with self.assertRaises(TypeError):
            Dataset("123")

    def test_non_iterable_rejected(self):
        with self.assertRaises(TypeError):
            Dataset(5)

    def test_nan_and_infinity_rejected(self):
        with self.assertRaises(ValueError):
            Dataset([1, float("nan")])
        with self.assertRaises(ValueError):
            Dataset([1, float("inf")])

    def test_failed_load_keeps_old_data(self):
        dataset = Dataset([1, 2])
        with self.assertRaises(TypeError):
            dataset.load_data([1, "x"])
        self.assertEqual(dataset.get_data(), [1, 2])

    def test_private_attribute_is_used(self):
        self.assertTrue(hasattr(Dataset([1]), "_data"))


class TestDatasetExtras(unittest.TestCase):
    def test_sorted_data_is_refreshed_after_load(self):
        dataset = Dataset([3, 1, 2])
        self.assertEqual(dataset.get_sorted_data(), [1, 2, 3])
        dataset.load_data([9, 8])
        self.assertEqual(dataset.get_sorted_data(), [8, 9])

    def test_iteration_and_repr(self):
        dataset = Dataset([2, 1])
        self.assertEqual(list(dataset), [2, 1])
        self.assertEqual(repr(dataset), "Dataset([2, 1])")


if __name__ == "__main__":
    unittest.main()
