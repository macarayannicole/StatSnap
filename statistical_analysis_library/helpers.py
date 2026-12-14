"""Helper functions shared by the library and its demo program."""

import csv
import math
import re


def median_of_sorted(sorted_values):
    """Return the median of a list that is already sorted.

    Args:
        sorted_values (list): Numbers in ascending order.

    Returns:
        float: The middle value, or the average of the two middle values.

    Raises:
        ValueError: If the list is empty.
    """
    count = len(sorted_values)
    if count == 0:
        raise ValueError("Cannot take the median of an empty list.")
    middle = count // 2
    if count % 2 == 1:
        return sorted_values[middle]
    return (sorted_values[middle - 1] + sorted_values[middle]) / 2


def parse_numbers(text):
    """Turn text such as ``"4, 8 15;16"`` into a list of numbers.

    Commas, semicolons, and whitespace all work as separators.

    Args:
        text (str): The text to read.

    Returns:
        list: Whole-number tokens become ``int``; the rest become ``float``.

    Raises:
        TypeError: If ``text`` is not a string.
        ValueError: If a token is not a number.
    """
    if not isinstance(text, str):
        raise TypeError("parse_numbers() needs a string.")
    tokens = [token for token in re.split(r"[,;\s]+", text.strip()) if token]
    numbers_found = []
    for token in tokens:
        try:
            numbers_found.append(int(token))
        except ValueError:
            try:
                numbers_found.append(float(token))
            except ValueError:
                raise ValueError(f"'{token}' is not a number.") from None
    return numbers_found


def read_csv_column(path, column=0):
    """Read one column of a CSV file as a list of numbers.

    Args:
        path (str): Path to the CSV file.
        column (int or str): Column position (0-based) or header name.
            If a name is given, the first row must be a header row.

    Returns:
        list: The numeric values in that column. A non-numeric first row is
        treated as a header and skipped when ``column`` is a position.

    Raises:
        KeyError: If a named column is not in the header.
        ValueError: If a value is not numeric or the column is empty.
    """
    with open(path, newline="", encoding="utf-8") as handle:
        rows = [row for row in csv.reader(handle) if row]

    if not rows:
        raise ValueError("The CSV file is empty.")

    if isinstance(column, str):
        header = [name.strip() for name in rows[0]]
        if column not in header:
            raise KeyError(f"Column '{column}' not found. Available: {header}")
        index = header.index(column)
        body = rows[1:]
    else:
        index = column
        body = rows
        try:
            float(rows[0][index])
        except ValueError:
            body = rows[1:]  # first row looks like a header
        except IndexError:
            raise ValueError(f"Column {column} does not exist.") from None

    values = []
    for line_number, row in enumerate(body, start=1):
        try:
            values.append(parse_numbers(row[index])[0])
        except (IndexError, ValueError):
            raise ValueError(
                f"Row {line_number}: cannot read a number from column {column!r}."
            ) from None
    if not values:
        raise ValueError("No numeric values found in that column.")
    return values


def format_number(value, decimals=2):
    """Format a number for reports.

    Args:
        value (int or float): The number to format.
        decimals (int): Digits after the decimal point.

    Returns:
        str: The number as text, for example ``"3.14"``.
    """
    return f"{value:.{decimals}f}"


def mean_of(values):
    """Return the arithmetic mean, using ``math.fsum`` to limit rounding error."""
    return math.fsum(values) / len(values)


def percentile_of_sorted(sorted_values, percent):
    """Return a percentile using linear interpolation between closest ranks.

    Args:
        sorted_values (list): Non-empty numbers in ascending order.
        percent (float): A number from 0 to 100.

    Raises:
        ValueError: If the list is empty or ``percent`` is out of range.
    """
    if not sorted_values:
        raise ValueError("Cannot take a percentile of an empty list.")
    if not 0 <= percent <= 100:
        raise ValueError("Percent must be between 0 and 100.")
    position = (len(sorted_values) - 1) * percent / 100
    low = math.floor(position)
    high = math.ceil(position)
    gap = sorted_values[high] - sorted_values[low]
    return sorted_values[low] + gap * (position - low)


def _beta_continued_fraction(a, b, x):
    """Evaluate the incomplete beta continued fraction (Lentz's method)."""
    tiny = 1e-300

    def guard(number):
        return number if abs(number) > tiny else tiny

    c = 1.0
    d = 1.0 / guard(1.0 - (a + b) * x / (a + 1.0))
    result = d
    for m in range(1, 500):
        even = m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m))
        odd = -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))
        for term in (even, odd):
            d = 1.0 / guard(1.0 + term * d)
            c = guard(1.0 + term / c)
            result *= d * c
        if abs(d * c - 1.0) < 1e-14:
            return result
    raise ArithmeticError("Incomplete beta function did not converge.")


def regularized_beta(x, a, b):
    """Return the regularized incomplete beta function I_x(a, b)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    front = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
        + a * math.log(x) + b * math.log1p(-x)
    )
    # Use the symmetry relation where it makes the fraction converge faster.
    if x < (a + 1) / (a + b + 2):
        return front * _beta_continued_fraction(a, b, x) / a
    return 1.0 - front * _beta_continued_fraction(b, a, 1 - x) / b


def t_critical_value(confidence, degrees_of_freedom):
    """Return the two-sided critical value of Student's t distribution.

    The tail probability is computed with the incomplete beta function and
    then inverted by bisection, so no lookup table or SciPy is needed.

    Args:
        confidence (float): Confidence level between 0 and 1, such as 0.95.
        degrees_of_freedom (int): Usually the sample size minus 1.

    Raises:
        ValueError: If either argument is out of range.
    """
    if not 0 < confidence < 1:
        raise ValueError("Confidence must be between 0 and 1.")
    if degrees_of_freedom < 1:
        raise ValueError("Degrees of freedom must be at least 1.")
    alpha = 1 - confidence

    def two_tail(t):
        ratio = degrees_of_freedom / (degrees_of_freedom + t * t)
        return regularized_beta(ratio, degrees_of_freedom / 2, 0.5)

    low, high = 0.0, 1.0
    while two_tail(high) > alpha:
        high *= 2
    for _ in range(100):
        middle = (low + high) / 2
        if two_tail(middle) > alpha:
            low = middle
        else:
            high = middle
    return (low + high) / 2
