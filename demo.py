"""Demonstration of StatSnap: The Statistical Analysis Library.

Run with the built-in sample data:
    python demo.py

Or analyze your own numbers:
    python demo.py 4 8 15 16 23 42
"""

import sys

from statistical_analysis_library import (
    CentralTendency,
    Dataset,
    Distribution,
    StatisticalSummary,
    Variability,
)
from statistical_analysis_library.helpers import parse_numbers

SAMPLE_SCORES = [85, 90, 78, 92, 88, 76, 95, 85, 89, 85]


def heading(title):
    """Print a section heading."""
    print(f"\n--- {title} ---")


def main(values):
    """Walk through every class using ``values``."""
    heading("1. Dataset (encapsulation)")
    dataset = Dataset(values)
    print("Stored data :", dataset.get_data())
    copy = dataset.get_data()
    copy.append(9999)  # changing the copy must not change the dataset
    print("After editing the copy, dataset still has", len(dataset), "values")

    heading("2. Analyzers (polymorphism)")
    analyzers = [
        CentralTendency(dataset),
        Variability(dataset),
        Distribution(dataset),
    ]
    for analyzer in analyzers:
        print(f"{type(analyzer).__name__:16}", analyzer.analyze())

    heading("3. Sample vs. population")
    variability = Variability(dataset)
    print("Population variance:", round(variability.variance(sample=False), 4))
    if len(dataset) > 1:
        print("Sample variance    :", round(variability.variance(sample=True), 4))

    print("Weighted mean (later values count more):",
          round(CentralTendency(dataset).weighted_mean(range(1, len(dataset) + 1)), 4))
    print("Z-scores:", [round(z, 2) for z in variability.z_scores()])

    heading("4. Error handling")
    for bad_input in ([], [1, "two", 3], "12345"):
        try:
            Dataset(bad_input)
        except (TypeError, ValueError) as error:
            print(f"{bad_input!r:18} -> {type(error).__name__}: {error}")

    heading("5. Statistical summary report")
    StatisticalSummary(dataset).display_report()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        main(parse_numbers(" ".join(sys.argv[1:])))
    else:
        main(SAMPLE_SCORES)
