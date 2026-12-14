"""Abstract base class shared by every analyzer."""

from abc import ABC, abstractmethod

from .dataset import Dataset


class StatisticalAnalyzer(ABC):
    """Base class that holds a validated dataset and declares ``analyze()``.

    Subclasses (inheritance) must implement :meth:`analyze`. Each one does so
    in its own way, so callers can treat all analyzers the same
    (polymorphism).
    """

    def __init__(self, dataset):
        """Store the dataset to analyze.

        Args:
            dataset (Dataset or iterable): A Dataset, or a plain list of
                numbers that will be wrapped in a Dataset and validated.

        Raises:
            TypeError: If the values are not numeric.
            ValueError: If the dataset has no values.
        """
        if not isinstance(dataset, Dataset):
            dataset = Dataset(dataset)
        if len(dataset) == 0:
            raise ValueError("Dataset cannot be empty.")
        self._dataset = dataset

    @property
    def dataset(self):
        """Dataset: The dataset being analyzed."""
        return self._dataset

    @abstractmethod
    def analyze(self):
        """Run the analysis.

        Returns:
            dict: Result names mapped to their values.
        """
