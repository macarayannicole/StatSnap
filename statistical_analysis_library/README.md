# StatSnap: The Statistical Analysis Library

> **Instant statistics for any dataset.** From raw numbers to a clear report in a few lines of Python.

A dependency-free Python library for descriptive and introductory inferential statistical analysis of numeric datasets. It calculates the mean, median, mode, range, variance, standard deviation, frequency distribution, and quartiles, and can combine everything into one readable report.

**Group:** DS2A-G7 | **Focus:** Statistics

## Features

| Feature | Class | Methods |
|---|---|---|
| Central tendency | `CentralTendency` | `mean()`, `median()`, `mode()`, `geometric_mean()`, `harmonic_mean()`, `trimmed_mean()`, `weighted_mean()`, `confidence_interval()` |
| Variability | `Variability` | `data_range()`, `variance()`, `standard_deviation()`, `interquartile_range()`, `mean_absolute_deviation()`, `median_absolute_deviation()`, `standard_error()`, `coefficient_of_variation()`, `z_scores()` |
| Distribution | `Distribution` | `frequency()`, `frequency_table()`, `quartiles()`, `percentile()`, `five_number_summary()`, `outliers()`, `skewness()`, `kurtosis()`, `histogram()` |
| Statistical summary | `StatisticalSummary` | `summarize()`, `interpret()`, `report_text()`, `display_report()` |

Every analyzer also has `analyze()`, which runs all of its calculations and returns a dictionary.

## Requirements

- Python 3.8 or newer
- No third-party packages (`pytest` is optional for running tests)

## Installation

```bash
git clone https://github.com/<your-group>/statistical-analysis-library.git
cd statistical-analysis-library

# Recommended: create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -e .                 # optional: installs the package
```

Using a virtual environment avoids the "externally managed environment" error that some Linux and macOS systems show when installing with the system Python.

You can also use the library without installing it by running Python from the project folder.

## Quick Start

```python
from statistical_analysis_library import (
    CentralTendency, Variability, Distribution, StatisticalSummary
)

scores = [85, 90, 78, 92, 88, 76, 95, 85, 89, 85]

print(CentralTendency(scores).mean())            # 86.3
print(CentralTendency(scores).mode())            # [85]
print(Variability(scores).standard_deviation())  # 5.5865...
print(Distribution(scores).quartiles())          # {'Q1': 85, 'Q2': 86.5, 'Q3': 90}

StatisticalSummary(scores).display_report()
```

Run the full demonstration:

```bash
python demo.py                       # built-in sample data
python demo.py 4 8 15 16 23 42       # your own numbers
```

## Design Decisions

- **Population vs. sample:** variance and standard deviation divide by *n* by default. Use `Variability(data, sample=True)` or `variance(sample=True)` for *n − 1*.
- **Mode:** returns a list of all most-frequent values. An empty list means no value repeats.
- **Quartiles:** median-of-halves method. Q2 is the median; Q1 and Q3 are the medians of the lower and upper halves (the middle value is excluded from both halves when *n* is odd). At least 2 values are required.
- **Confidence interval:** Student's t, computed from the incomplete beta function (no SciPy).
- **Percentiles and IQR:** linear interpolation; `quartiles()` and outlier fences keep median-of-halves.
- **Undefined results:** measures that do not exist for the data return `None`.
- **Validation:** `Dataset` rejects empty data, strings, non-numeric items, booleans, NaN, and infinity.

## Project Structure

```
statistical-analysis-library/
├── statistical_analysis_library/
│   ├── __init__.py
│   ├── dataset.py            # Dataset (encapsulation, validation)
│   ├── analyzer.py           # StatisticalAnalyzer (abstract base class)
│   ├── central_tendency.py   # CentralTendency
│   ├── variability.py        # Variability
│   ├── distribution.py       # Distribution
│   ├── summary.py            # StatisticalSummary
│   └── helpers.py            # parse_numbers, read_csv_column, format_number, ...
├── tests/                    # unit and integration tests
├── demo.py                   # demonstration script
├── pyproject.toml
├── requirements.txt
├── LICENSE
└── README.md
```

### OOP principles

- **Encapsulation:** `Dataset` keeps data in a private `_data` attribute and returns copies.
- **Inheritance:** `CentralTendency`, `Variability`, and `Distribution` extend the abstract `StatisticalAnalyzer`.
- **Polymorphism:** each analyzer implements `analyze()` differently, and `StatisticalSummary` calls them all the same way.

## Running the Tests

```bash
python -m unittest discover -v
# or, if pytest is installed:
pytest
```

## Team

| Member | Responsibility |
|---|---|
| Macarayan | Project oversight; `Dataset` and `StatisticalAnalyzer` |
| Amper | `CentralTendency` |
| Mitumog | `Variability` |
| Ubanan | `Distribution` |
| Rayos | `StatisticalSummary`, documentation, and testing |

## License

Released under the [MIT License](LICENSE).
