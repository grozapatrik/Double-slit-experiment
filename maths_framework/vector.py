"""Custom 3D vector implementation for geometry and wave propagation."""

import math
from typing import Union

Number = Union[int, float]


class Vector3D:
    """Represents a 3D vector (x, y, z).

    Attributes:
        x (float): X component.
        y (float): Y component.
        z (float): Z component.
    """

    def __init__(self, x: Number = 0.0, y: Number = 0.0, z: Number = 0.0) -> None:
        """Initialize a 3D vector with validation.

        Args:
            x: X coordinate (finite int or float, not bool).
            y: Y coordinate (finite int or float, not bool).
            z: Z coordinate (finite int or float, not bool).

        Raises:
            TypeError: If any component is not an int or float (or is a bool).
            ValueError: If any component is NaN or infinite.
        """
        self._x = self._validate_scalar(x, "x")
        self._y = self._validate_scalar(y, "y")
        self._z = self._validate_scalar(z, "z")

    @staticmethod
    def _validate_scalar(value: object, name: str = "scalar") -> float:
        """Validate that a value is a finite real number."""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be an int or float, got {type(value).__name__}.")
        if not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number.")
        return float(value)

    @property
    def x(self) -> float:
        """Return the x component."""
        return self._x

    @property
    def y(self) -> float:
        """Return the y component."""
        return self._y

    @property
    def z(self) -> float:
        """Return the z component."""
        return self._z

    def to_tuple(self) -> tuple[float, float, float]:
        """Return the vector components as an (x, y, z) tuple."""
        return (self._x, self._y, self._z)

    def __repr__(self) -> str:
        """Return an unambiguous string representation."""
        return f"Vector3D({self._x}, {self._y}, {self._z})"

    def __str__(self) -> str:
        """Return a human-readable string like '(1.0, 2.0, 3.0)'."""
        return f"({self._x}, {self._y}, {self._z})"