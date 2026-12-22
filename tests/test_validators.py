"""Unit tests for simulation input validators."""

import math
import pytest

from services.validators import (
    ValidationError,
    parse_float,
    validate_range,
    validate_int_range,
    validate_slit_geometry,
)


def test_parse_float_valid():
    assert parse_float(5, "wavelength") == 5.0
    assert parse_float(2.5, "wavelength") == 2.5
    assert parse_float(" 3,75 ", "wavelength") == 3.75


def test_parse_float_invalid():
    with pytest.raises(ValidationError):
        parse_float(True, "x")
    with pytest.raises(ValidationError):
        parse_float("   ", "x")
    with pytest.raises(ValidationError):
        parse_float("abc", "x")
    with pytest.raises(ValidationError):
        parse_float([1.0], "x")
    with pytest.raises(ValidationError):
        parse_float(math.inf, "x")
    with pytest.raises(ValidationError):
        parse_float(math.nan, "x")

def test_validate_range():
    assert validate_range("1.5", "distance", 1.0, 10.0) == 1.5
    with pytest.raises(ValidationError):
        validate_range(0.5, "distance", 1.0, 10.0)
    with pytest.raises(ValidationError):
        validate_range(12.0, "distance", 1.0, 10.0)


def test_validate_int_range():
    assert validate_int_range(100, "points", 10, 500) == 100
    assert validate_int_range(" 50 ", "points", 10, 500) == 50

    with pytest.raises(ValidationError):
        validate_int_range(False, "points", 10, 500)
    with pytest.raises(ValidationError):
        validate_int_range("", "points", 10, 500)
    with pytest.raises(ValidationError):
        validate_int_range("12.5", "points", 10, 500)
    with pytest.raises(ValidationError):
        validate_int_range(12.5, "points", 10, 500)
    with pytest.raises(ValidationError):
        validate_int_range(5, "points", 10, 500)
    with pytest.raises(ValidationError):
        validate_int_range(600, "points", 10, 500)

def test_validate_slit_geometry():
    validate_slit_geometry(0.2, 2.0)
    with pytest.raises(ValidationError):
        validate_slit_geometry(2.0, 2.0)
    with pytest.raises(ValidationError):
        validate_slit_geometry(2.5, 2.0)