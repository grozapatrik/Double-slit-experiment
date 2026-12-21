"""Custom matrix implementation for linear algebra and 3D transformations."""

import math
from typing import Sequence, Union

Number = Union[int, float]


class Matrix:
    """Represents a 2D mathematical matrix of real numbers.

    Attributes:
        rows (int): Number of rows.
        cols (int): Number of columns.
    """

    def __init__(self, data: Sequence[Sequence[Number]]) -> None:
        """Initialize a matrix from a non-empty 2D sequence of real numbers.

        Args:
            data: A rectangular sequence of sequences containing finite ints or floats.

        Raises:
            TypeError: If data is not a sequence of sequences or contains non-numeric values.
            ValueError: If data is empty, jagged, or contains NaN/infinite values.
        """
        if not isinstance(data, (list, tuple)) or len(data) == 0:
            raise ValueError("Matrix data must be a non-empty list or tuple of rows.")

        parsed_rows: list[list[float]] = []
        expected_cols = None

        for row in data:
            if not isinstance(row, (list, tuple)) or len(row) == 0:
                raise ValueError("Each matrix row must be a non-empty list or tuple.")
            if expected_cols is None:
                expected_cols = len(row)
            elif len(row) != expected_cols:
                raise ValueError("All matrix rows must have the same length.")

            parsed_row = [self._validate_scalar(val) for val in row]
            parsed_rows.append(parsed_row)

        self._data = parsed_rows
        self._rows = len(parsed_rows)
        self._cols = expected_cols

    @staticmethod
    def _validate_scalar(value: object) -> float:
        """Validate that a value is a finite real number."""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"Matrix entries must be int or float, got {type(value).__name__}.")
        if not math.isfinite(value):
            raise ValueError("Matrix entries must be finite numbers.")
        return float(value)

    @property
    def rows(self) -> int:
        """Return the number of rows."""
        return self._rows

    @property
    def cols(self) -> int:
        """Return the number of columns."""
        return self._cols

    @property
    def shape(self) -> tuple[int, int]:
        """Return the (rows, cols) dimensions of the matrix."""
        return (self._rows, self._cols)

    def get(self, row: int, col: int) -> float:
        """Return the entry at (row, col).

        Raises:
            IndexError: If row or col is out of bounds.
        """
        if not (0 <= row < self._rows and 0 <= col < self._cols):
            raise IndexError(
                f"Index ({row}, {col}) out of bounds for matrix of shape {self.shape}."
            )
        return self._data[row][col]

    def to_list(self) -> list[list[float]]:
        """Return a deep copy of the matrix data as a nested list."""
        return [row[:] for row in self._data]

    def __repr__(self) -> str:
        """Return an unambiguous string representation."""
        return f"Matrix({self._data})"

    def __str__(self) -> str:
        """Return a readable multi-line representation of the matrix."""
        return "\n".join(str(row) for row in self._data)