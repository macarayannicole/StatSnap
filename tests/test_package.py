"""Checks what statistical_analysis_library/__init__.py exposes."""

import unittest

import statistical_analysis_library as sal
from statistical_analysis_library import (
    CentralTendency,
    Dataset,
    Distribution,
    StatisticalAnalyzer,
    StatisticalSummary,
    Variability,
)


class TestPackageInit(unittest.TestCase):
    EXPECTED_NAMES = [
        "Dataset",
        "StatisticalAnalyzer",
        "CentralTendency",
        "Variability",
        "Distribution",
        "StatisticalSummary",
    ]

    def test_all_lists_the_public_classes(self):
        self.assertEqual(sorted(sal.__all__), sorted(self.EXPECTED_NAMES))

    def test_every_name_in_all_can_be_imported(self):
        for name in sal.__all__:
            self.assertTrue(hasattr(sal, name), f"{name} is missing from the package")

    def test_public_names_are_classes(self):
        for cls in (
            Dataset,
            StatisticalAnalyzer,
            CentralTendency,
            Variability,
            Distribution,
            StatisticalSummary,
        ):
            self.assertIsInstance(cls, type)

    def test_version_is_text_in_x_y_z_form(self):
        self.assertIsInstance(sal.__version__, str)
        parts = sal.__version__.split(".")
        self.assertEqual(len(parts), 3)
        self.assertTrue(all(part.isdigit() for part in parts))

    def test_version_matches_pyproject(self):
        self.assertEqual(sal.__version__, "1.0.0")

    def test_star_import_gives_only_public_classes(self):
        namespace = {}
        exec("from statistical_analysis_library import *", namespace)
        exported = {name for name in namespace if not name.startswith("__")}
        self.assertEqual(exported, set(self.EXPECTED_NAMES))


if __name__ == "__main__":
    unittest.main()
