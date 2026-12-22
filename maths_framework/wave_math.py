"""Custom wave propagation and interference mathematics for the double-slit experiment."""

import math
from typing import Union

from maths_framework.complex_number import ComplexNumber
from maths_framework.vector import Vector3D

Number = Union[int, float]


def _validate_positive_number(value: object, name: str) -> float:
    """Validate that value is a finite, strictly positive real number."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be an int or float, got {type(value).__name__}.")
    if not math.isfinite(value) or value <= 0.0:
        raise ValueError(f"{name} must be a finite positive number.")
    return float(value)

def _validate_non_negative_number(value: object, name: str) -> float:
    """Validate that value is a finite, non-negative real number."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be an int or float, got {type(value).__name__}.")
    if not math.isfinite(value) or value < 0.0:
        raise ValueError(f"{name} must be a finite non-negative number.")
    return float(value)

def wave_number(wavelength: Number) -> float:
    """Compute the spatial wave number k = 2 * pi / wavelength.

    Args:
        wavelength: Positive wavelength lambda (in consistent length units).

    Returns:
        The wave number k in radians per unit length.
    """
    lam = _validate_positive_number(wavelength, "wavelength")
    return (2.0 * math.pi) / lam


def spherical_wave_amplitude(
    source: Vector3D,
    target: Vector3D,
    wavelength: Number,
    amplitude: Number = 1.0,
    phase_offset: Number = 0.0,
) -> ComplexNumber:
    """Compute the complex amplitude of a spherical wave at a target 3D point.

    Uses psi(r) = (A / r) * exp(i * (k * r + phase_offset)).

    Args:
        source: 3D position of the wave source.
        target: 3D position where the wave is evaluated.
        wavelength: Positive wavelength of the wave.
        amplitude: Non-negative base amplitude A.
        phase_offset: Initial phase shift in radians.

    Returns:
        ComplexNumber representing the wave's amplitude and phase at target.

    Raises:
        TypeError: If source/target are not Vector3D or numeric inputs are invalid.
        ValueError: If wavelength <= 0, amplitude < 0, or source equals target.
    """
    if not isinstance(source, Vector3D) or not isinstance(target, Vector3D):
        raise TypeError("source and target must be Vector3D instances.")
    if isinstance(phase_offset, bool) or not isinstance(phase_offset, (int, float)):
        raise TypeError(f"phase_offset must be an int or float, got {type(phase_offset).__name__}.")
    if not math.isfinite(phase_offset):
        raise ValueError("phase_offset must be a finite number.")

    amp = _validate_non_negative_number(amplitude, "amplitude")
    distance = source.distance_to(target)
    if distance == 0.0:
        raise ValueError("target position cannot coincide with source position (distance is 0).")

    k = wave_number(wavelength)
    phase = k * distance + float(phase_offset)
    return ComplexNumber.from_polar(amp / distance, phase)