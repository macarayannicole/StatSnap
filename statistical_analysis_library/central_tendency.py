"""CentralTendency analyzer: mean, median, and mode."""

import math
from collections import Counter

from .analyzer import StatisticalAnalyzer
from .helpers import mean_of, median_of_sorted, t_critical_value


class CentralTendency(StatisticalAnalyzer):
    """Calculates the mean (several kinds), median, mode, and
    a confidence interval for the mean of a dataset."""

    def mean(self):
        """Calculate the arithmetic mean.

        Returns:
            float: The mean of all values.
        """
        return mean_of(self._dataset.get_data())

    def median(self):
        """Calculate the median (middle value).

        Returns:
            float: The middle value, or the average of the two middle values
            when the dataset has an even number of values.
        """
        return median_of_sorted(self._dataset.get_sorted_data())

    def mode(self):
        """Find the most frequent value(s).

        Returns:
            list: Every value that appears most often, in ascending order.
            An empty list means no value repeats, so there is no mode.
        """
        counts = Counter(self._dataset.get_data())
        highest = max(counts.values())
        if highest == 1:
            return []
        return sorted(value for value, count in counts.items() if count == highest)

    def geometric_mean(self):
        """Return the geometric mean, or None if any value is not positive."""
        data = self._dataset.get_data()
        if min(data) <= 0:
            return None
        return math.exp(math.fsum(math.log(v) for v in data) / len(data))

    def harmonic_mean(self):
        """Return the harmonic mean, or None if any value is not positive."""
        data = self._dataset.get_data()
        if min(data) <= 0:
            return None
        return len(data) / math.fsum(1 / v for v in data)

    def trimmed_mean(self, proportion=0.1):
        """Return the mean after cutting extreme values from both ends.

        Args:
            proportion (float): Share removed from each end, from 0 up to
                (not including) 0.5. The number cut is rounded down.

        Raises:
            ValueError: If ``proportion`` is out of range.
        """
        if not 0 <= proportion < 0.5:
            raise ValueError("Proportion must be at least 0 and below 0.5.")
        data = self._dataset.get_sorted_data()
        cut = int(len(data) * proportion)
        return mean_of(data[cut : len(data) - cut])

    def weighted_mean(self, weights):
        """Return the mean with one weight per value, in the original order.

        Raises:
            ValueError: If the lengths differ, a weight is negative, or all
                weights are zero.
        """
        data = self._dataset.get_data()
        weights = self._dataset.validate_data(weights)
        if len(weights) != len(data):
            raise ValueError("Give exactly one weight per value.")
        if min(weights) < 0 or math.fsum(weights) == 0:
            raise ValueError("Weights must be non-negative and not all zero.")
        total = math.fsum(v * w for v, w in zip(data, weights))
        return total / math.fsum(weights)

    def confidence_interval(self, confidence=0.95):
        """Return a Student's t confidence interval for the mean.

        The data is treated as a random sample from a larger population.

        Args:
            confidence (float): Level between 0 and 1.

        Returns:
            tuple: ``(lower, upper)``, or None with fewer than 2 values.

        Raises:
            ValueError: If ``confidence`` is out of range.
        """
        if not 0 < confidence < 1:
            raise ValueError("Confidence must be between 0 and 1.")
        data = self._dataset.get_data()
        count = len(data)
        if count < 2:
            return None
        average = mean_of(data)
        variance = math.fsum((v - average) ** 2 for v in data) / (count - 1)
        margin = t_critical_value(confidence, count - 1) * math.sqrt(variance / count)
        return (average - margin, average + margin)

    def analyze(self):
        """Run all central tendency calculations.

        Returns:
            dict: Each measure by name. Undefined measures are None.
        """
        return {
            "mean": self.mean(),
            "median": self.median(),
            "mode": self.mode(),
            "geometric_mean": self.geometric_mean(),
            "harmonic_mean": self.harmonic_mean(),
            "trimmed_mean": self.trimmed_mean(),
            "confidence_interval": self.confidence_interval(),
        }
