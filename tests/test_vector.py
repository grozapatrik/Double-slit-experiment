"""Unit tests for the custom Vector3D class."""

import math
import pytest
from maths_framework.vector import Vector3D


def test_init_properties_and_formatting():
    v = Vector3D(1, -2.5, 3)
    assert v.x == 1.0
    assert v.y == -2.5
    assert v.z == 3.0
    assert v.to_tuple() == (1.0, -2.5, 3.0)
    assert repr(v) == "Vector3D(1.0, -2.5, 3.0)"
    assert str(v) == "(1.0, -2.5, 3.0)"


def test_init_validation():
    with pytest.raises(TypeError):
        Vector3D("1", 0, 0)
    with pytest.raises(TypeError):
        Vector3D(0, True, 0)
    with pytest.raises(ValueError):
        Vector3D(0, 0, math.inf)
    with pytest.raises(ValueError):
        Vector3D(math.nan, 0, 0)


def test_arithmetic_operations():
    a = Vector3D(1, 2, 3)
    b = Vector3D(4, -5, 6)

    assert a + b == Vector3D(5, -3, 9)
    assert b - a == Vector3D(3, -7, 3)
    assert a * 2 == Vector3D(2, 4, 6)
    assert 2 * a == Vector3D(2, 4, 6)
    assert Vector3D(2, 4, 6) / 2 == a
    assert -a == Vector3D(-1, -2, -3)


def test_arithmetic_errors():
    a = Vector3D(1, 2, 3)
    with pytest.raises(TypeError):
        _ = a + (1, 2, 3)
    with pytest.raises(TypeError):
        _ = a * "2"
    with pytest.raises(ZeroDivisionError):
        _ = a / 0


def test_dot_cross_magnitude_and_normalize():
    i = Vector3D(1, 0, 0)
    j = Vector3D(0, 1, 0)
    k = Vector3D(0, 0, 1)

    assert math.isclose(i.dot(j), 0.0)
    assert i.cross(j) == k

    v = Vector3D(3, 4, 0)
    assert math.isclose(v.magnitude_squared(), 25.0)
    assert math.isclose(v.magnitude(), 5.0)
    assert v.normalize() == Vector3D(0.6, 0.8, 0.0)

    with pytest.raises(ValueError):
        Vector3D(0, 0, 0).normalize()


def test_distance_and_equality():
    a = Vector3D(1, 2, 3)
    b = Vector3D(4, 6, 3)
    assert math.isclose(a.distance_to(b), 5.0)
    assert a != "not a vector"
    assert a == Vector3D(1.0, 2.0, 3.0)