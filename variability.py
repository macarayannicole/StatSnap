"""Variability analyzer: range, variance, and standard deviation."""

import math

from .analyzer import StatisticalAnalyzer
from .helpers import mean_of, median_of_sorted, percentile_of_sorted


class Variability(StatisticalAnalyzer):
    """Calculates the range, variance, and standard deviation of a dataset.

    By default the formulas treat the data as a whole population (divide by
    n). Pass ``sample=True`` to use the sample formulas (divide by n - 1).
    """

    def __init__(self, dataset, sample=False):
        """Create the analyzer.

        Args:
            dataset (Dataset or iterable): The data to analyze.
            sample (bool): Use sample formulas (n - 1) when True.
        """
        super().__init__(dataset)
        self._sample = bool(sample)

    @property
    def is_sample(self):
        """bool: True when the sample formulas (n - 1) are used."""
        return self._sample

    def data_range(self):
        """Calculate the range.

        Returns:
            float: Largest value minus smallest value.
        """
        data = self._dataset.get_data()
        return max(data) - min(data)

    def variance(self, sample=None):
        """Calculate the variance.

        Args:
            sample (bool, optional): Override the analyzer's setting for this
                call. True divides by n - 1; False divides by n.

        Returns:
            float: The variance.

        Raises:
            ValueError: If the sample variance is requested for one value.
        """
        use_sample = self._sample if sample is None else sample
        data = self._dataset.get_data()
        count = len(data)
        if use_sample and count < 2:
            raise ValueError("Sample variance needs at least 2 values.")
        average = mean_of(data)
        squared_gaps = math.fsum((value - average) ** 2 for value in data)
        return squared_gaps / (count - 1 if use_sample else count)

    def standard_deviation(self, sample=None):
        """Calculate the standard deviation.

        Args:
            sample (bool, optional): Same meaning as in :meth:`variance`.

        Returns:
            float: The square root of the variance.
        """
        return math.sqrt(self.variance(sample))

    def interquartile_range(self):
        """Return the spread of the middle half (75th - 25th percentile).

        Uses linear interpolation, so it can differ slightly from the
        median-of-halves quartiles in ``Distribution.quartiles()``.
        """
        data = self._dataset.get_sorted_data()
        return percentile_of_sorted(data, 75) - percentile_of_sorted(data, 25)

    def mean_absolute_deviation(self):
        """Return the average distance of the values from the mean."""
        data = self._dataset.get_data()
        average = mean_of(data)
        return mean_of([abs(v - average) for v in data])

    def median_absolute_deviation(self):
        """Return the median distance from the median (resists outliers)."""
        data = self._dataset.get_sorted_data()
        middle = median_of_sorted(data)
        return median_of_sorted(sorted(abs(v - middle) for v in data))

    def standard_error(self):
        """Return the standard error of the mean, or None for one value."""
        count = len(self._dataset)
        if count < 2:
            return None
        return self.standard_deviation(sample=True) / math.sqrt(count)

    def coefficient_of_variation(self):
        """Return standard deviation / |mean|, or None if the mean is zero."""
        average = mean_of(self._dataset.get_data())
        if average == 0:
            return None
        return self.standard_deviation() / abs(average)

    def z_scores(self):
        """Return how many standard deviations each value is from the mean.

        The list follows the original order. All scores are 0 when every
        value is the same.
        """
        data = self._dataset.get_data()
        if max(data) == min(data):
            return [0.0] * len(data)
        average = mean_of(data)
        deviation = self.standard_deviation()
        return [(v - average) / deviation for v in data]

    def analyze(self):
        """Run all variability calculations.

        Returns:
            dict: Each measure by name. Undefined measures are None.
        """
        return {
            "range": self.data_range(),
            "variance": self.variance(),
            "standard_deviation": self.standard_deviation(),
            "interquartile_range": self.interquartile_range(),
            "mean_absolute_deviation": self.mean_absolute_deviation(),
            "median_absolute_deviation": self.median_absolute_deviation(),
            "standard_error": self.standard_error(),
            "coefficient_of_variation": self.coefficient_of_variation(),
        }
