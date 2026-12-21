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

    @staticmethod
    def _validate_vector(other: object) -> "Vector3D":
        """Ensure the operand is a Vector3D instance."""
        if not isinstance(other, Vector3D):
            raise TypeError(f"Expected Vector3D, got {type(other).__name__}.")
        return other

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

    def __add__(self, other: "Vector3D") -> "Vector3D":
        """Add two 3D vectors."""
        o = self._validate_vector(other)
        return Vector3D(self._x + o._x, self._y + o._y, self._z + o._z)

    def __sub__(self, other: "Vector3D") -> "Vector3D":
        """Subtract another 3D vector."""
        o = self._validate_vector(other)
        return Vector3D(self._x - o._x, self._y - o._y, self._z - o._z)

    def __mul__(self, scalar: Number) -> "Vector3D":
        """Multiply the vector by a scalar."""
        s = self._validate_scalar(scalar, "scalar")
        return Vector3D(self._x * s, self._y * s, self._z * s)

    def __rmul__(self, scalar: Number) -> "Vector3D":
        """Support scalar * Vector3D."""
        return self.__mul__(scalar)

    def __truediv__(self, scalar: Number) -> "Vector3D":
        """Divide the vector by a non-zero scalar.

        Raises:
            ZeroDivisionError: If scalar is zero.
        """
        s = self._validate_scalar(scalar, "scalar")
        if s == 0.0:
            raise ZeroDivisionError("Cannot divide a vector by zero.")
        return Vector3D(self._x / s, self._y / s, self._z / s)

    def __neg__(self) -> "Vector3D":
        """Return the negated vector (-v)."""
        return Vector3D(-self._x, -self._y, -self._z)

    def dot(self, other: "Vector3D") -> float:
        """Compute the dot product (v · other)."""
        o = self._validate_vector(other)
        return self._x * o._x + self._y * o._y + self._z * o._z

    def cross(self, other: "Vector3D") -> "Vector3D":
        """Compute the cross product (v × other)."""
        o = self._validate_vector(other)
        return Vector3D(
            self._y * o._z - self._z * o._y,
            self._z * o._x - self._x * o._z,
            self._x * o._y - self._y * o._x,
        )

    def magnitude_squared(self) -> float:
        """Return |v|^2."""
        return self.dot(self)

    def magnitude(self) -> float:
        """Return the Euclidean length |v|."""
        return math.sqrt(self.magnitude_squared())

    def normalize(self) -> "Vector3D":
        """Return the unit vector pointing in the same direction.

        Raises:
            ValueError: If normalizing the zero vector.
        """
        mag = self.magnitude()
        if mag == 0.0:
            raise ValueError("Cannot normalize a zero vector.")
        return self / mag

    def distance_to(self, other: "Vector3D") -> float:
        """Compute the Euclidean distance to another 3D point/vector."""
        o = self._validate_vector(other)
        return (self - o).magnitude()

    def is_close(self, other: "Vector3D", tol: float = 1e-9) -> bool:
        """Check approximate equality between two vectors."""
        o = self._validate_vector(other)
        return (
            math.isclose(self._x, o._x, abs_tol=tol)
            and math.isclose(self._y, o._y, abs_tol=tol)
            and math.isclose(self._z, o._z, abs_tol=tol)
        )

    def __eq__(self, other: object) -> bool:
        """Return True if two vectors are approximately equal."""
        if not isinstance(other, Vector3D):
            return False
        return self.is_close(other)

    def __repr__(self) -> str:
        """Return an unambiguous string representation."""
        return f"Vector3D({self._x}, {self._y}, {self._z})"

    def __str__(self) -> str:
        """Return a human-readable string like '(1.0, 2.0, 3.0)'."""
        return f"({self._x}, {self._y}, {self._z})"