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