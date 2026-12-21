"""Custom matrix implementation for linear algebra and 3D transformations."""

import math
from typing import Sequence, Union
from maths_framework.vector import Vector3D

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

    @classmethod
    def identity(cls, size: int) -> "Matrix":
        """Create an identity matrix of shape (size, size).

        Raises:
            TypeError: If size is not an int (or is a bool).
            ValueError: If size is less than 1.
        """
        if isinstance(size, bool) or not isinstance(size, int):
            raise TypeError(f"Matrix size must be an int, got {type(size).__name__}.")
        if size < 1:
            raise ValueError("Matrix size must be at least 1.")
        data = [[1.0 if r == c else 0.0 for c in range(size)] for r in range(size)]
        return cls(data)

    def transpose(self) -> "Matrix":
        """Return the transpose of the matrix (rows swapped with columns)."""
        result = [
            [self._data[r][c] for r in range(self._rows)]
            for c in range(self._cols)
        ]
        return Matrix(result)

    def determinant(self) -> float:
        """Compute the determinant of a 1x1, 2x2, or 3x3 square matrix.

        Raises:
            ValueError: If matrix is not square or larger than 3x3.
        """
        if self._rows != self._cols:
            raise ValueError(f"Determinant requires a square matrix, got {self.shape}.")
        d = self._data
        if self._rows == 1:
            return d[0][0]
        if self._rows == 2:
            return d[0][0] * d[1][1] - d[0][1] * d[1][0]
        if self._rows == 3:
            return (
                d[0][0] * (d[1][1] * d[2][2] - d[1][2] * d[2][1])
                - d[0][1] * (d[1][0] * d[2][2] - d[1][2] * d[2][0])
                + d[0][2] * (d[1][0] * d[2][1] - d[1][1] * d[2][0])
            )
        raise ValueError(f"Determinant is only supported up to 3x3, got {self.shape}.")

    def is_close(self, other: "Matrix", tol: float = 1e-9) -> bool:
        """Check approximate equality between two matrices."""
        o = self._validate_same_shape(other)
        return all(
            math.isclose(self._data[r][c], o._data[r][c], abs_tol=tol)
            for r in range(self._rows)
            for c in range(self._cols)
        )

    def __eq__(self, other: object) -> bool:
        """Return True if two matrices have the same shape and are approximately equal."""
        if not isinstance(other, Matrix) or self.shape != other.shape:
            return False
        return self.is_close(other)

    def __repr__(self) -> str:
        """Return an unambiguous string representation."""
        return f"Matrix({self._data})"

    def __str__(self) -> str:
        """Return a readable multi-line representation of the matrix."""
        return "\n".join(str(row) for row in self._data)

    def _validate_same_shape(self, other: object) -> "Matrix":
        """Ensure other is a Matrix with the exact same dimensions."""
        if not isinstance(other, Matrix):
            raise TypeError(f"Expected Matrix, got {type(other).__name__}.")
        if self.shape != other.shape:
            raise ValueError(
                f"Matrix dimensions must match: {self.shape} vs {other.shape}."
            )
        return other

    def __add__(self, other: "Matrix") -> "Matrix":
        """Add two matrices of the same dimensions."""
        o = self._validate_same_shape(other)
        result = [
            [self._data[r][c] + o._data[r][c] for c in range(self._cols)]
            for r in range(self._rows)
        ]
        return Matrix(result)

    def __sub__(self, other: "Matrix") -> "Matrix":
        """Subtract another matrix of the same dimensions."""
        o = self._validate_same_shape(other)
        result = [
            [self._data[r][c] - o._data[r][c] for c in range(self._cols)]
            for r in range(self._rows)
        ]
        return Matrix(result)

    def multiply_vector(self, vector: Vector3D) -> Vector3D:
        """Multiply a 3x3 matrix by a 3D vector.

        Raises:
            TypeError: If vector is not a Vector3D.
            ValueError: If matrix shape is not (3, 3).
        """
        if not isinstance(vector, Vector3D):
            raise TypeError(f"Expected Vector3D, got {type(vector).__name__}.")
        if self.shape != (3, 3):
            raise ValueError(f"Matrix must be 3x3 to multiply a Vector3D, got {self.shape}.")

        vx, vy, vz = vector.x, vector.y, vector.z
        x = self._data[0][0] * vx + self._data[0][1] * vy + self._data[0][2] * vz
        y = self._data[1][0] * vx + self._data[1][1] * vy + self._data[1][2] * vz
        z = self._data[2][0] * vx + self._data[2][1] * vy + self._data[2][2] * vz
        return Vector3D(x, y, z)

    def __mul__(self, other: Union[Number, "Matrix", Vector3D]) -> Union["Matrix", Vector3D]:
        """Multiply matrix by a scalar, another Matrix, or a Vector3D.

        Raises:
            TypeError: If operand type is unsupported.
            ValueError: If matrix dimensions are incompatible for multiplication.
        """
        if isinstance(other, Vector3D):
            return self.multiply_vector(other)

        if isinstance(other, Matrix):
            if self._cols != other._rows:
                raise ValueError(
                    f"Incompatible shapes for multiplication: {self.shape} and {other.shape}."
                )
            result = [
                [
                    sum(self._data[r][k] * other._data[k][c] for k in range(self._cols))
                    for c in range(other._cols)
                ]
                for r in range(self._rows)
            ]
            return Matrix(result)

        scalar = self._validate_scalar(other)
        result = [
            [self._data[r][c] * scalar for c in range(self._cols)]
            for r in range(self._rows)
        ]
        return Matrix(result)

    def __rmul__(self, scalar: Number) -> "Matrix":
        """Support scalar * Matrix."""
        return self.__mul__(scalar)

    