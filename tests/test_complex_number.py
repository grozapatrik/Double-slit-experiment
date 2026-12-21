"""Unit tests for the custom ComplexNumber class."""

import math
import pytest
from maths_framework.complex_number import ComplexNumber


def test_init_and_properties():
    z = ComplexNumber(3, -4.5)
    assert z.real == 3.0
    assert z.imag == -4.5
    assert str(z) == "3.0 - 4.5i"
    assert repr(z) == "ComplexNumber(3.0, -4.5)"
    assert str(ComplexNumber(1, 2)) == "1.0 + 2.0i"


def test_init_validation():
    with pytest.raises(TypeError):
        ComplexNumber("1", 0)
    with pytest.raises(TypeError):
        ComplexNumber(True, 0)
    with pytest.raises(ValueError):
        ComplexNumber(math.inf, 0)
    with pytest.raises(ValueError):
        ComplexNumber(0, math.nan)


def test_arithmetic_operations():
    a = ComplexNumber(3, 4)
    b = ComplexNumber(1, -2)

    assert (a + b) == ComplexNumber(4, 2)
    assert (2 + a) == ComplexNumber(5, 4)
    assert (a - b) == ComplexNumber(2, 6)
    assert (10 - b) == ComplexNumber(9, 2)
    assert (a * b) == ComplexNumber(11, -2)
    assert (2 * b) == ComplexNumber(2, -4)
    assert (a / b) == ComplexNumber(-1, 2)
    assert (-b) == ComplexNumber(-1, 2)


def test_arithmetic_errors():
    a = ComplexNumber(1, 2)
    with pytest.raises(ZeroDivisionError):
        _ = a / ComplexNumber(0, 0)
    with pytest.raises(TypeError):
        _ = a + "invalid"
    with pytest.raises(TypeError):
        _ = a * False


def test_conjugate_magnitude_and_phase():
    z = ComplexNumber(3, 4)
    assert z.conjugate() == ComplexNumber(3, -4)
    assert math.isclose(z.magnitude_squared(), 25.0)
    assert math.isclose(z.magnitude(), 5.0)
    assert math.isclose(abs(z), 5.0)
    assert math.isclose(ComplexNumber(0, 1).phase(), math.pi / 2)


def test_polar_and_exp():
    z = ComplexNumber.from_polar(2.0, math.pi / 2)
    assert z.is_close(ComplexNumber(0.0, 2.0))

    with pytest.raises(ValueError):
        ComplexNumber.from_polar(-1.0, 0.0)

    euler = ComplexNumber(0.0, math.pi).exp()
    assert euler.is_close(ComplexNumber(-1.0, 0.0))


def test_equality():
    assert ComplexNumber(2.0, 0.0) == 2
    assert ComplexNumber(1.0, 2.0) != "not a complex"
    assert ComplexNumber(1.0, 2.0) != True