"""Unit tests for the custom Matrix class."""

import math
import pytest
from maths_framework.matrix import Matrix


def test_init_properties_and_formatting():
    m = Matrix([[1, 2], [3.5, -4]])
    assert m.rows == 2
    assert m.cols == 2
    assert m.shape == (2, 2)
    assert m.get(0, 1) == 2.0
    assert m.get(1, 0) == 3.5
    assert m.to_list() == [[1.0, 2.0], [3.5, -4.0]]
    assert repr(m) == "Matrix([[1.0, 2.0], [3.5, -4.0]])"
    assert str(m) == "[1.0, 2.0]\n[3.5, -4.0]"


def test_init_validation():
    with pytest.raises(ValueError):
        Matrix([])
    with pytest.raises(ValueError):
        Matrix([[]])
    with pytest.raises(ValueError):
        Matrix([[1, 2], [3]])
    with pytest.raises(TypeError):
        Matrix([["a", 1]])
    with pytest.raises(TypeError):
        Matrix([[True, 0]])
    with pytest.raises(ValueError):
        Matrix([[math.inf, 0]])
    with pytest.raises(ValueError):
        Matrix([[math.nan, 0]])


def test_get_out_of_bounds():
    m = Matrix([[1, 2], [3, 4]])
    with pytest.raises(IndexError):
        m.get(2, 0)
    with pytest.raises(IndexError):
        m.get(0, -1)