"""Distribution analyzer: frequency distribution and quartiles."""

import math
from collections import Counter

from .analyzer import StatisticalAnalyzer
from .helpers import mean_of, median_of_sorted, percentile_of_sorted


class Distribution(StatisticalAnalyzer):
    """Finds how often each value occurs and splits the data into quartiles."""

    def frequency(self):
        """Count how many times each value appears.

        Returns:
            dict: Each value mapped to its count, ordered by value.
        """
        counts = Counter(self._dataset.get_data())
        return {value: counts[value] for value in sorted(counts)}

    def quartiles(self):
        """Calculate the quartiles with the median-of-halves method.

        Q2 is the median. Q1 is the median of the lower half and Q3 is the
        median of the upper half. For an odd number of values the middle value
        is left out of both halves.

        Returns:
            dict: Keys ``"Q1"``, ``"Q2"``, and ``"Q3"``.

        Raises:
            ValueError: If the dataset has fewer than 2 values.
        """
        data = self._dataset.get_sorted_data()
        count = len(data)
        if count < 2:
            raise ValueError("Quartiles need at least 2 values.")
        lower_half = data[: count // 2]
        upper_half = data[(count + 1) // 2:]
        return {
            "Q1": median_of_sorted(lower_half),
            "Q2": median_of_sorted(data),
            "Q3": median_of_sorted(upper_half),
        }

    def percentile(self, percent):
        """Return the value at ``percent`` (0 to 100), with interpolation."""
        return percentile_of_sorted(self._dataset.get_sorted_data(), percent)

    def five_number_summary(self):
        """Return the minimum, Q1, median, Q3, and maximum."""
        data = self._dataset.get_sorted_data()
        return {"min": data[0], **self.quartiles(), "max": data[-1]}

    def outliers(self, factor=1.5):
        """Find outliers with Tukey's fences.

        Args:
            factor (float): Fence distance in multiples of Q3 - Q1.

        Returns:
            dict: ``"lower_fence"``, ``"upper_fence"``, and ``"values"``.

        Raises:
            ValueError: If ``factor`` is negative or there are under 2 values.
        """
        if factor < 0:
            raise ValueError("Factor cannot be negative.")
        quartiles = self.quartiles()
        spread = quartiles["Q3"] - quartiles["Q1"]
        low = quartiles["Q1"] - factor * spread
        high = quartiles["Q3"] + factor * spread
        found = [v for v in self._dataset.get_sorted_data() if v < low or v > high]
        return {"lower_fence": low, "upper_fence": high, "values": found}

    def _central_moment(self, order):
        """Return the population central moment of the given order."""
        data = self._dataset.get_data()
        average = mean_of(data)
        return mean_of([(v - average) ** order for v in data])

    def skewness(self):
        """Return the bias-corrected sample skewness.

        Positive means a longer right tail. None is returned with fewer than
        3 values or when all values are equal.
        """
        data = self._dataset.get_sorted_data()
        n = len(data)
        if n < 3 or data[0] == data[-1]:
            return None
        g1 = self._central_moment(3) / self._central_moment(2) ** 1.5
        return g1 * math.sqrt(n * (n - 1)) / (n - 2)

    def kurtosis(self):
        """Return the bias-corrected sample excess kurtosis (normal = 0).

        None is returned with fewer than 4 values or when all are equal.
        """
        data = self._dataset.get_sorted_data()
        n = len(data)
        if n < 4 or data[0] == data[-1]:
            return None
        g2 = self._central_moment(4) / self._central_moment(2) ** 2 - 3
        return ((n + 1) * g2 + 6) * (n - 1) / ((n - 2) * (n - 3))

    def frequency_table(self):
        """Return count, relative and cumulative frequency for each value."""
        total = len(self._dataset)
        running = 0
        table = []
        for value, count in self.frequency().items():
            running += count
            table.append(
                {
                    "value": value,
                    "count": count,
                    "relative": count / total,
                    "cumulative": running / total,
                }
            )
        return table

    def histogram(self, bins=None):
        """Group the values into equal-width bins.

        Args:
            bins (int, optional): Number of bins. By default the
                Freedman-Diaconis rule is used (Sturges' rule when the
                interquartile range is zero), limited to 50 bins.

        Returns:
            list: ``(low, high, count)`` tuples. Every bin includes its low
            edge; only the last one also includes its high edge.

        Raises:
            ValueError: If ``bins`` is not a positive whole number.
        """
        if bins is not None and (not isinstance(bins, int) or bins < 1):
            raise ValueError("Bins must be a positive whole number.")
        data = self._dataset.get_sorted_data()
        low, high = data[0], data[-1]
        if low == high:
            return [(low, high, len(data))]
        if bins is None:
            spread = self.percentile(75) - self.percentile(25)
            if spread > 0:
                width = 2 * spread / len(data) ** (1 / 3)
                bins = math.ceil((high - low) / width)
            else:
                bins = math.ceil(math.log2(len(data))) + 1
            bins = min(bins, 50)
        width = (high - low) / bins
        edges = [low + i * width for i in range(bins)] + [high]
        counts = [0] * bins
        for value in data:
            counts[min(int((value - low) / width), bins - 1)] += 1
        return [(edges[i], edges[i + 1], counts[i]) for i in range(bins)]

    def analyze(self):
        """Run all distribution calculations.

        Returns:
            dict: Frequency, quartiles, outliers, shape measures, histogram.
        """
        enough = len(self._dataset) >= 2  # quartiles need 2 values
        return {
            "frequency": self.frequency(),
            "quartiles": self.quartiles() if enough else None,
            "outliers": self.outliers() if enough else None,
            "skewness": self.skewness(),
            "kurtosis": self.kurtosis(),
            "histogram": self.histogram(),
        }
