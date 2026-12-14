"""Dataset class: stores and validates the numbers that analyzers work on."""

import math
import numbers
from collections.abc import Iterable


class Dataset:
    """Holds a validated collection of numeric values.

    The values are kept in a private attribute (``_data``) and can only be
    read through :meth:`get_data`, which returns a copy. This protects the
    stored data from being changed by accident (encapsulation).
    """

    def __init__(self, data=None):
        """Create a dataset, optionally loading values right away.

        Args:
            data (iterable, optional): Numbers to store.

        Raises:
            TypeError: If ``data`` is not an iterable of real numbers.
            ValueError: If ``data`` is empty or contains NaN/infinity.
        """
        self._data = []
        self._sorted = None
        if data is not None:
            self.load_data(data)

    def load_data(self, data):
        """Validate ``data`` and store it, replacing any earlier values.

        Args:
            data (iterable): Numbers to store.

        Raises:
            TypeError: If ``data`` is not an iterable of real numbers.
            ValueError: If ``data`` is empty or contains NaN/infinity.
        """
        self._data = self.validate_data(data)
        self._sorted = None  # the cached order is now out of date

    def get_data(self):
        """Return a copy of the stored values.

        Returns:
            list: A new list, so callers cannot modify the stored data.
        """
        return list(self._data)

    def get_sorted_data(self):
        """Return a sorted copy of the values.

        The sort is done once and cached until new data is loaded.
        """
        if self._sorted is None:
            self._sorted = sorted(self._data)
        return list(self._sorted)

    def validate_data(self, data):
        """Check that ``data`` is a non-empty collection of real numbers.

        Args:
            data (iterable): The values to check.

        Returns:
            list: The values as a new list.

        Raises:
            TypeError: If ``data`` is a string or not iterable, or if any item
                is not a real number (booleans are rejected too).
            ValueError: If ``data`` is empty or has NaN or infinite values.
        """
        if isinstance(data, (str, bytes)) or not isinstance(data, Iterable):
            raise TypeError("Data must be a list, tuple, or other iterable of numbers.")

        values = list(data)
        if not values:
            raise ValueError("Dataset cannot be empty.")

        for position, value in enumerate(values):
            if isinstance(value, bool) or not isinstance(value, numbers.Real):
                raise TypeError(
                    f"Non-numeric value {value!r} at position {position}."
                )
            if math.isnan(value) or math.isinf(value):
                raise ValueError(
                    f"Invalid value {value!r} at position {position} (NaN/infinity)."
                )
        return values

    def __len__(self):
        """Return the number of stored values."""
        return len(self._data)

    def __iter__(self):
        """Iterate over a copy of the values."""
        return iter(self.get_data())

    def __repr__(self):
        """Return a short text form showing the stored values."""
        return f"Dataset({self._data!r})"
