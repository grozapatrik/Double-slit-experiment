"""Unit tests for wave_math functions."""

import math
import pytest

from maths_framework.complex_number import ComplexNumber
from maths_framework.vector import Vector3D
from maths_framework.wave_math import (
    _validate_non_negative_number,
    _validate_positive_number,
    spherical_wave_amplitude,
    wave_number,
    intensity_from_amplitude,
    sinc,
    superpose_waves,
    double_slit_intensity,
    single_slit_envelope,
)


def test_number_validators():
    assert _validate_positive_number(2.5, "x") == 2.5
    assert _validate_non_negative_number(0, "x") == 0.0

    with pytest.raises(TypeError):
        _validate_positive_number("2", "x")
    with pytest.raises(TypeError):
        _validate_positive_number(True, "x")
    with pytest.raises(ValueError):
        _validate_positive_number(0, "x")
    with pytest.raises(ValueError):
        _validate_positive_number(math.inf, "x")

    with pytest.raises(TypeError):
        _validate_non_negative_number(False, "x")
    with pytest.raises(ValueError):
        _validate_non_negative_number(-0.1, "x")
    with pytest.raises(ValueError):
        _validate_non_negative_number(math.nan, "x")


def test_wave_number():
    assert math.isclose(wave_number(1.0), 2.0 * math.pi)
    assert math.isclose(wave_number(0.5), 4.0 * math.pi)
    with pytest.raises(ValueError):
        wave_number(-1.0)


def test_spherical_wave_amplitude():
    source = Vector3D(0, 0, 0)
    target = Vector3D(2, 0, 0)
    # At distance = 2 and wavelength = 2, k * r = 2 * pi -> phase = 0 (real positive).
    psi = spherical_wave_amplitude(source, target, wavelength=2.0, amplitude=4.0)
    assert psi == ComplexNumber(2.0, 0.0)

    # Half wavelength shift gives pi phase -> negative real part.
    psi_shifted = spherical_wave_amplitude(
        source, target, wavelength=2.0, amplitude=4.0, phase_offset=math.pi
    )
    assert psi_shifted == ComplexNumber(-2.0, 0.0)


def test_spherical_wave_amplitude_validation():
    origin = Vector3D(0, 0, 0)
    with pytest.raises(TypeError):
        spherical_wave_amplitude((0, 0, 0), origin, wavelength=1.0)
    with pytest.raises(TypeError):
        spherical_wave_amplitude(origin, Vector3D(1, 0, 0), wavelength=1.0, phase_offset="0")
    with pytest.raises(ValueError):
        spherical_wave_amplitude(origin, Vector3D(1, 0, 0), wavelength=1.0, phase_offset=math.inf)
    with pytest.raises(ValueError):
        spherical_wave_amplitude(origin, origin, wavelength=1.0)

def test_superpose_waves():
    w1 = ComplexNumber(1.0, 2.0)
    w2 = ComplexNumber(3.0, -5.0)
    assert superpose_waves([w1, w2]) == ComplexNumber(4.0, -3.0)
    assert superpose_waves([]) == ComplexNumber(0.0, 0.0)

    # Destructive interference cancels out.
    assert superpose_waves([w1, -w1]) == ComplexNumber(0.0, 0.0)

    with pytest.raises(TypeError):
        superpose_waves("not a sequence")
    with pytest.raises(TypeError):
        superpose_waves([w1, 1.0])


def test_intensity_from_amplitude():
    assert math.isclose(intensity_from_amplitude(ComplexNumber(3.0, 4.0)), 25.0)
    assert math.isclose(intensity_from_amplitude(ComplexNumber(0.0, 0.0)), 0.0)
    with pytest.raises(TypeError):
        intensity_from_amplitude(3.0)


def test_sinc():
    assert math.isclose(sinc(0.0), 1.0)
    assert math.isclose(sinc(1e-15), 1.0)
    assert math.isclose(sinc(math.pi / 2), 2.0 / math.pi)
    assert math.isclose(sinc(math.pi), 0.0, abs_tol=1e-12)

    with pytest.raises(TypeError):
        sinc(True)
    with pytest.raises(TypeError):
        sinc("0")
    with pytest.raises(ValueError):
        sinc(math.nan)

def test_single_slit_envelope():
    slit = Vector3D(0, 0, 0)
    # Straight ahead (y = 0) -> sin(theta) = 0 -> sinc(0) = 1.0
    assert math.isclose(
        single_slit_envelope(slit, Vector3D(0, 0, 10), slit_width=1.0, wavelength=0.5),
        1.0,
    )

    with pytest.raises(TypeError):
        single_slit_envelope((0, 0, 0), Vector3D(0, 0, 1), slit_width=1.0, wavelength=0.5)
    with pytest.raises(ValueError):
        single_slit_envelope(slit, slit, slit_width=1.0, wavelength=0.5)


def test_double_slit_intensity_constructive_and_detector():
    slit1 = Vector3D(0, -1, 0)
    slit2 = Vector3D(0, 1, 0)
    center = Vector3D(0, 0, 10)

    # Equal distances -> waves arrive in phase -> quantum intensity is 2x classical intensity.
    quantum = double_slit_intensity(
        slit1, slit2, center, wavelength=0.5, slit_width=0.2, detector_enabled=False
    )
    classical = double_slit_intensity(
        slit1, slit2, center, wavelength=0.5, slit_width=0.2, detector_enabled=True
    )
    assert math.isclose(quantum, 2.0 * classical, rel_tol=1e-9)

    with pytest.raises(TypeError):
        double_slit_intensity(
            slit1, slit2, center, wavelength=0.5, slit_width=0.2, detector_enabled="yes"
        )


def test_double_slit_intensity_destructive():
    # Choose distances that differ by half a wavelength (0.5) -> waves cancel out.
    slit1 = Vector3D(0, 0, 0)
    slit2 = Vector3D(0, 0.5, 0)
    target = Vector3D(0, 10, 0)
    # Distance1 = 10.0, Distance2 = 9.5 -> delta = 0.5 = wavelength / 2
    quantum = double_slit_intensity(
        slit1, slit2, target, wavelength=1.0, slit_width=0.01, detector_enabled=False
    )
    classical = double_slit_intensity(
        slit1, slit2, target, wavelength=1.0, slit_width=0.01, detector_enabled=True
    )
    assert quantum < classical