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

def single_slit_envelope(
    slit_center: Vector3D,
    target: Vector3D,
    slit_width: Number,
    wavelength: Number,
) -> float:
    """Compute the single-slit diffraction envelope sinc(pi * a * sin(theta) / lambda).

    Assumes the slit separation and screen transverse axis lie along the Y axis.

    Args:
        slit_center: 3D position of the slit center.
        target: 3D position on the observation screen.
        slit_width: Positive width a of the slit.
        wavelength: Positive wavelength lambda.

    Returns:
        Diffraction envelope factor in [-1, 1].

    Raises:
        TypeError: If slit_center/target are not Vector3D or numeric inputs are invalid.
        ValueError: If slit_width <= 0, wavelength <= 0, or target equals slit_center.
    """
    if not isinstance(slit_center, Vector3D) or not isinstance(target, Vector3D):
        raise TypeError("slit_center and target must be Vector3D instances.")

    width = _validate_positive_number(slit_width, "slit_width")
    lam = _validate_positive_number(wavelength, "wavelength")
    distance = slit_center.distance_to(target)
    if distance == 0.0:
        raise ValueError("target position cannot coincide with slit_center.")

    sin_theta = (target.y - slit_center.y) / distance
    beta = (math.pi * width * sin_theta) / lam
    return sinc(beta)


def double_slit_intensity(
    slit1: Vector3D,
    slit2: Vector3D,
    target: Vector3D,
    wavelength: Number,
    slit_width: Number,
    detector_enabled: bool = False,
) -> float:
    """Compute the light/particle intensity at a 3D target point behind two slits.

    When detector_enabled is False, waves superpose coherently (quantum interference):
        I = |psi_1 + psi_2|^2
    When detector_enabled is True, which-path information destroys interference:
        I = |psi_1|^2 + |psi_2|^2

    Args:
        slit1: 3D center position of the first slit.
        slit2: 3D center position of the second slit.
        target: 3D position on the observation screen.
        wavelength: Positive wavelength of the wave.
        slit_width: Positive width of each slit.
        detector_enabled: If True, disables interference (classical sum).

    Returns:
        Non-negative real intensity value at the target point.

    Raises:
        TypeError: If detector_enabled is not a bool or arguments have invalid types.
        ValueError: If wavelength/slit_width are not positive or target coincides with a slit.
    """
    if not isinstance(detector_enabled, bool):
        raise TypeError(
            f"detector_enabled must be a bool, got {type(detector_enabled).__name__}."
        )

    env1 = single_slit_envelope(slit1, target, slit_width, wavelength)
    env2 = single_slit_envelope(slit2, target, slit_width, wavelength)

    psi1 = spherical_wave_amplitude(slit1, target, wavelength, amplitude=abs(env1))
    psi2 = spherical_wave_amplitude(slit2, target, wavelength, amplitude=abs(env2))

    if detector_enabled:
        return intensity_from_amplitude(psi1) + intensity_from_amplitude(psi2)

    total_psi = superpose_waves([psi1, psi2])
    return intensity_from_amplitude(total_psi)

def normalize_values(values: Sequence[Number]) -> list[float]:
    """Normalize a sequence of non-negative values to the [0.0, 1.0] range.

    If all values are zero, returns a list of zeros of the same length.

    Args:
        values: Non-empty sequence of non-negative real numbers.

    Returns:
        A list of normalized float values in [0.0, 1.0].

    Raises:
        TypeError: If values is not a list or tuple, or contains non-numeric items.
        ValueError: If values is empty or contains negative, NaN, or infinite numbers.
    """
    if not isinstance(values, (list, tuple)):
        raise TypeError("values must be a list or tuple of numbers.")
    if len(values) == 0:
        raise ValueError("values cannot be empty.")

    validated = [_validate_non_negative_number(v, "value") for v in values]
    max_val = max(validated)
    if max_val == 0.0:
        return [0.0 for _ in validated]
    return [v / max_val for v in validated]


def compute_screen_profile(
    slit_separation: Number,
    screen_distance: Number,
    screen_width: Number,
    num_points: int,
    wavelength: Number,
    slit_width: Number,
    detector_enabled: bool = False,
    normalize: bool = True,
) -> tuple[list[float], list[float]]:
    """Compute the 1D intensity profile across the observation screen along the Y axis.

    The two slits are positioned at (0, -d/2, 0) and (0, +d/2, 0), and the screen
    lies parallel to the Y axis at z = screen_distance.

    Args:
        slit_separation: Positive distance d between the two slit centers.
        screen_distance: Positive distance L from the slits plane to the screen.
        screen_width: Positive total width of the observation screen along Y.
        num_points: Integer number of sampling points (>= 2).
        wavelength: Positive wavelength of the wave.
        slit_width: Positive width of each slit.
        detector_enabled: If True, disables interference (classical sum).
        normalize: If True, normalizes intensities to [0.0, 1.0].

    Returns:
        A tuple (positions_y, intensities).

    Raises:
        TypeError: If num_points is not an int (or is a bool), or flags are not bool.
        ValueError: If num_points < 2 or any physical dimension is not positive.
    """
    d = _validate_positive_number(slit_separation, "slit_separation")
    dist = _validate_positive_number(screen_distance, "screen_distance")
    width = _validate_positive_number(screen_width, "screen_width")
    if isinstance(num_points, bool) or not isinstance(num_points, int):
        raise TypeError(f"num_points must be an int, got {type(num_points).__name__}.")
    if num_points < 2:
        raise ValueError("num_points must be at least 2.")
    if not isinstance(normalize, bool):
        raise TypeError(f"normalize must be a bool, got {type(normalize).__name__}.")

    slit1 = Vector3D(0.0, -d / 2.0, 0.0)
    slit2 = Vector3D(0.0, d / 2.0, 0.0)

    half_width = width / 2.0
    step = width / (num_points - 1)

    positions: list[float] = []
    intensities: list[float] = []
    for i in range(num_points):
        y = -half_width + i * step
        target = Vector3D(0.0, y, dist)
        intensity = double_slit_intensity(
            slit1,
            slit2,
            target,
            wavelength=wavelength,
            slit_width=slit_width,
            detector_enabled=detector_enabled,
        )
        positions.append(y)
        intensities.append(intensity)

    if normalize:
        intensities = normalize_values(intensities)

    return positions, intensities