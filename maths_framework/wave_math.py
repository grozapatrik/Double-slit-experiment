"""Custom wave propagation and interference mathematics for the double-slit experiment."""

import math
from typing import Sequence, Union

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

def superpose_waves(amplitudes: Sequence[ComplexNumber]) -> ComplexNumber:
    """Compute the total complex amplitude by summing individual wave amplitudes.

    Args:
        amplitudes: Sequence of ComplexNumber instances representing waves.

    Returns:
        The resulting superposed ComplexNumber amplitude.

    Raises:
        TypeError: If amplitudes is not a sequence or contains non-ComplexNumber items.
    """
    if not isinstance(amplitudes, (list, tuple)):
        raise TypeError("amplitudes must be a list or tuple of ComplexNumber instances.")

    total = ComplexNumber(0.0, 0.0)
    for amp in amplitudes:
        if not isinstance(amp, ComplexNumber):
            raise TypeError(f"Expected ComplexNumber, got {type(amp).__name__}.")
        total = total + amp
    return total

def intensity_from_amplitude(amplitude: ComplexNumber) -> float:
    """Compute wave intensity I = |psi|^2 from a complex amplitude.

    Args:
        amplitude: Complex wave amplitude psi.

    Returns:
        Non-negative real intensity value.

    Raises:
        TypeError: If amplitude is not a ComplexNumber.
    """
    if not isinstance(amplitude, ComplexNumber):
        raise TypeError(f"Expected ComplexNumber, got {type(amplitude).__name__}.")
    return amplitude.magnitude_squared()

def sinc(x: Number) -> float:
    """Compute the unnormalized sinc function: sin(x) / x, with sinc(0) = 1.

    Used to model single-slit diffraction envelopes.

    Args:
        x: Finite real angle/phase parameter.

    Returns:
        The value of sin(x) / x (or 1.0 when x is 0).

    Raises:
        TypeError: If x is not an int or float (or is a bool).
        ValueError: If x is NaN or infinite.
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"x must be an int or float, got {type(x).__name__}")
    if not math.isfinite(x):
        raise ValueError("x must be a finite number.")
    if abs(x) < 1e-12:
        return 1.0
    return math.sin(float(x)) / float(x)