"""Custom complex number implementation for wave interference calculations."""

import math
from typing import Union

Number = Union[int, float]


class ComplexNumber:
    """Represents a complex number z = real + imag * i.

    Attributes:
        real (float): The real part of the complex number.
        imag (float): The imaginary part of the complex number.
    """

    def __init__(self, real: Number = 0.0, imag: Number = 0.0) -> None:
        """Initialize a complex number with validation.

        Args:
            real: Real component (int or float, not bool).
            imag: Imaginary component (int or float, not bool).

        Raises:
            TypeError: If real or imag is not a valid real number.
            ValueError: If real or imag is NaN or infinite.
        """
        self._real = self._validate_component(real, "real")
        self._imag = self._validate_component(imag, "imag")

    @staticmethod
    def _validate_component(value: object, name: str) -> float:
        """Validate that a component is a finite real number."""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} part must be an int or float, got {type(value).__name__}.")
        if not math.isfinite(value):
            raise ValueError(f"{name} part must be a finite number.")
        return float(value)

    @property
    def real(self) -> float:
        """Return the real part."""
        return self._real

    @property
    def imag(self) -> float:
        """Return the imaginary part."""
        return self._imag

    def _to_complex(self, other: object) -> "ComplexNumber":
        """Convert an int, float, or ComplexNumber to ComplexNumber."""
        if isinstance(other, ComplexNumber):
            return other
        if not isinstance(other, bool) and isinstance(other, (int, float)):
            return ComplexNumber(other, 0.0)
        raise TypeError(f"Unsupported operand type: {type(other).__name__}.")

    def __add__(self, other: Union["ComplexNumber", Number]) -> "ComplexNumber":
        """Add two complex numbers (or a complex and a real number)."""
        o = self._to_complex(other)
        return ComplexNumber(self._real + o._real, self._imag + o._imag)

    def __radd__(self, other: Number) -> "ComplexNumber":
        """Support real + ComplexNumber."""
        return self.__add__(other)

    def __sub__(self, other: Union["ComplexNumber", Number]) -> "ComplexNumber":
        """Subtract another complex or real number."""
        o = self._to_complex(other)
        return ComplexNumber(self._real - o._real, self._imag - o._imag)

    def __rsub__(self, other: Number) -> "ComplexNumber":
        """Support real - ComplexNumber."""
        return self._to_complex(other).__sub__(self)

    def __mul__(self, other: Union["ComplexNumber", Number]) -> "ComplexNumber":
        """Multiply two complex numbers (or a complex and a real number)."""
        o = self._to_complex(other)
        real = self._real * o._real - self._imag * o._imag
        imag = self._real * o._imag + self._imag * o._real
        return ComplexNumber(real, imag)

    def __rmul__(self, other: Number) -> "ComplexNumber":
        """Support real * ComplexNumber."""
        return self.__mul__(other)

    def __truediv__(self, other: Union["ComplexNumber", Number]) -> "ComplexNumber":
        """Divide by another complex or real number.

        Raises:
            ZeroDivisionError: If dividing by 0 + 0i.
        """
        o = self._to_complex(other)
        denom = o._real * o._real + o._imag * o._imag
        if denom == 0.0:
            raise ZeroDivisionError("Cannot divide by a zero complex number.")
        real = (self._real * o._real + self._imag * o._imag) / denom
        imag = (self._imag * o._real - self._real * o._imag) / denom
        return ComplexNumber(real, imag)

    def __neg__(self) -> "ComplexNumber":
        """Return the additive inverse (-z)."""
        return ComplexNumber(-self._real, -self._imag)

    def conjugate(self) -> "ComplexNumber":
        """Return the complex conjugate (real - imag * i)."""
        return ComplexNumber(self._real, -self._imag)

    def magnitude_squared(self) -> float:
        """Return |z|^2 = real^2 + imag^2 (directly proportional to wave intensity)."""
        return self._real * self._real + self._imag * self._imag

    def magnitude(self) -> float:
        """Return the modulus |z| = sqrt(real^2 + imag^2)."""
        return math.sqrt(self.magnitude_squared())

    def __abs__(self) -> float:
        """Return the modulus |z| when calling abs(z)."""
        return self.magnitude()

    def phase(self) -> float:
        """Return the argument (phase angle) in radians using atan2."""
        return math.atan2(self._imag, self._real)

    @classmethod
    def from_polar(cls, magnitude: Number, phase_rad: Number) -> "ComplexNumber":
        """Create a complex number from polar coordinates (r, theta).

        Args:
            magnitude: Non-negative radius r.
            phase_rad: Angle theta in radians.

        Raises:
            ValueError: If magnitude is negative.
        """
        r = cls._validate_component(magnitude, "magnitude")
        theta = cls._validate_component(phase_rad, "phase_rad")
        if r < 0.0:
            raise ValueError("Magnitude must be non-negative.")
        return cls(r * math.cos(theta), r * math.sin(theta))

    def exp(self) -> "ComplexNumber":
        """Compute e^z = e^real * (cos(imag) + i * sin(imag))."""
        e_real = math.exp(self._real)
        return ComplexNumber(e_real * math.cos(self._imag), e_real * math.sin(self._imag))

    def is_close(self, other: "ComplexNumber", tol: float = 1e-9) -> bool:
        """Check approximate equality between two complex numbers."""
        o = self._to_complex(other)
        return (
            math.isclose(self._real, o._real, abs_tol=tol)
            and math.isclose(self._imag, o._imag, abs_tol=tol)
        )

    def __eq__(self, other: object) -> bool:
        """Return True if two complex numbers are approximately equal."""
        if not isinstance(other, (ComplexNumber, int, float)) or isinstance(other, bool):
            return False
        return self.is_close(self._to_complex(other))

    def __repr__(self) -> str:
        """Return an unambiguous string representation."""
        return f"ComplexNumber({self._real}, {self._imag})"

    def __str__(self) -> str:
        """Return a human-readable string like '3.0 + 4.0i'."""
        sign = "+" if self._imag >= 0 else "-"
        return f"{self._real} {sign} {abs(self._imag)}i"