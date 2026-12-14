"""StatisticalSummary: combines every analyzer into one report."""

from .central_tendency import CentralTendency
from .dataset import Dataset
from .distribution import Distribution
from .helpers import format_number
from .variability import Variability


class StatisticalSummary:
    """Builds one organized report from the three analyzers (composition)."""

    def __init__(self, dataset, sample=False):
        """Create the summary.

        Args:
            dataset (Dataset or iterable): The data to summarize.
            sample (bool): Use sample formulas for variance/std. deviation.

        Raises:
            TypeError: If the values are not numeric.
            ValueError: If the dataset has no values.
        """
        if not isinstance(dataset, Dataset):
            dataset = Dataset(dataset)
        self._dataset = dataset
        self._analyzers = {
            "central_tendency": CentralTendency(dataset),
            "variability": Variability(dataset, sample=sample),
            "distribution": Distribution(dataset),
        }

    def summarize(self):
        """Run every analyzer and collect the results.

        Returns:
            dict: ``"count"``, ``"minimum"``, ``"maximum"``, ``"sample"``, plus one entry per analyzer, each holding that
            analyzer's ``analyze()`` result.
        """
        data = self._dataset.get_sorted_data()
        results = {
            "count": len(data),
            "minimum": data[0],
            "maximum": data[-1],
            "sample": self._analyzers["variability"].is_sample,
        }
        for name, analyzer in self._analyzers.items():
            results[name] = analyzer.analyze()  # polymorphic call
        return results

    def interpret(self):
        """Describe the results in plain English.

        The skewness cut-off of 0.5 is a common rule of thumb, not a test.

        Returns:
            list: Short sentences about shape and outliers.
        """
        shape = self._analyzers["distribution"]
        skew = shape.skewness()
        if skew is None:
            notes = ["Not enough variation or data to judge the shape."]
        elif skew > 0.5:
            notes = ["Right-skewed: the longer tail is toward high values."]
        elif skew < -0.5:
            notes = ["Left-skewed: the longer tail is toward low values."]
        else:
            notes = ["Roughly symmetric."]
        found = shape.outliers()["values"] if len(self._dataset) >= 2 else []
        if found:
            notes.append(
                f"{len(found)} outlier(s) found; compare the median with the mean."
            )
        else:
            notes.append("No outliers by the 1.5 x IQR rule.")
        return notes

    def report_text(self, decimals=2):
        """Build the report as text.

        Args:
            decimals (int): Digits after the decimal point for decimals.

        Returns:
            str: The formatted report.
        """
        results = self.summarize()
        central = results["central_tendency"]
        spread = results["variability"]
        shape = results["distribution"]

        def show(value):
            return "N/A" if value is None else format_number(value, decimals)

        interval = central["confidence_interval"]
        interval_text = (
            "N/A" if interval is None else f"{show(interval[0])} to {show(interval[1])}"
        )
        found = shape["outliers"]["values"] if shape["outliers"] else []
        outlier_text = ", ".join(map(show, found)) or "None"
        tallest = max(count for _, _, count in shape["histogram"])

        mode_text = (
            ", ".join(format_number(m, decimals) for m in central["mode"])
            if central["mode"]
            else "No mode (no value repeats)"
        )
        lines = [
            "=" * 40,
            "STATSNAP SUMMARY REPORT",
            "=" * 40,
            f"Number of values : {results['count']}",
            f"Minimum : {results['minimum']}",
            f"Maximum : {results['maximum']}",
            "",
            "Central Tendency",
            f"  Mean   : {format_number(central['mean'], decimals)}",
            f"  Median : {format_number(central['median'], decimals)}",
            f"  Mode   : {mode_text}",
            f"  Geometric mean : {show(central['geometric_mean'])}",
            f"  Harmonic mean  : {show(central['harmonic_mean'])}",
            f"  Trimmed mean   : {show(central['trimmed_mean'])}",
            f"  95% CI of mean : {interval_text}",
            "",
            "Variability",
            f"  Range              : {format_number(spread['range'], decimals)}",
            f"  Variance           : {format_number(spread['variance'], decimals)}",
            f"  Standard deviation : "
            f"{format_number(spread['standard_deviation'], decimals)}",
            f"  Interquartile range     : {show(spread['interquartile_range'])}",
            f"  Mean abs. deviation     : {show(spread['mean_absolute_deviation'])}",
            f"  Median abs. deviation   : {show(spread['median_absolute_deviation'])}",
            f"  Standard error          : {show(spread['standard_error'])}",
            f"  Coefficient of variation: {show(spread['coefficient_of_variation'])}",
            "",
            "Quartiles",
            *(
                [f"  {name} : {show(value)}" for name, value in shape["quartiles"].items()]
                if shape["quartiles"]
                else ["  Quartiles need at least 2 values"]
            ),
            "",
            "Shape and Outliers",
            f"  Skewness        : {show(shape['skewness'])}",
            f"  Excess kurtosis : {show(shape['kurtosis'])}",
            f"  Outliers        : {outlier_text}",
            "",
            "Frequency Distribution",
        ]
        for value, count in shape["frequency"].items():
            lines.append(f"  {value} : {count}")
        lines += ["", "Histogram"]
        for low, high, count in shape["histogram"]:
            bar = "#" * round(30 * count / tallest)
            lines.append(f"  {show(low):>8} - {show(high):>8} | {bar} {count}")
        lines += ["", "Interpretation"]
        lines += [f"  {note}" for note in self.interpret()]
        lines.append("=" * 40)
        return "\n".join(lines)

    def display_report(self, decimals=2):
        """Print the report to the screen.

        Args:
            decimals (int): Digits after the decimal point for decimals.
        """
        print(self.report_text(decimals))
