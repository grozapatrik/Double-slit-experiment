"""Unit tests for the custom Matrix class."""

import math
import pytest
from maths_framework.matrix import Matrix
from maths_framework.vector import Vector3D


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

def test_add_and_sub():
    a = Matrix([[1, 2], [3, 4]])
    b = Matrix([[5, 6], [7, 8]])

    assert (a + b).to_list() == [[6.0, 8.0], [10.0, 12.0]]
    assert (b - a).to_list() == [[4.0, 4.0], [4.0, 4.0]]

    with pytest.raises(TypeError):
        _ = a + [[1, 2], [3, 4]]
    with pytest.raises(ValueError):
        _ = a + Matrix([[1, 2, 3]])


def test_multiplication():
    a = Matrix([[1, 2, 3], [4, 5, 6]])
    b = Matrix([[7, 8], [9, 10], [11, 12]])

    assert (a * b).to_list() == [[58.0, 64.0], [139.0, 154.0]]
    assert (a * 2).to_list() == [[2.0, 4.0, 6.0], [8.0, 10.0, 12.0]]
    assert (2 * a).to_list() == [[2.0, 4.0, 6.0], [8.0, 10.0, 12.0]]

    with pytest.raises(ValueError):
        _ = Matrix([[1, 2]]) * Matrix([[1, 2]])
    with pytest.raises(TypeError):
        _ = a * "invalid"


def test_multiply_vector():
    rotation_z_90 = Matrix([[0, -1, 0], [1, 0, 0], [0, 0, 1]])
    v = Vector3D(1, 0, 5)
    assert rotation_z_90 * v == Vector3D(0, 1, 5)

    with pytest.raises(TypeError):
        Matrix([[1, 0, 0], [0, 1, 0], [0, 0, 1]]).multiply_vector((1, 2, 3))
    with pytest.raises(ValueError):
        Matrix([[1, 0], [0, 1]]).multiply_vector(v)

def test_identity_and_transpose():
    ident = Matrix.identity(3)
    assert ident.to_list() == [
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0],
    ]
    assert ident.transpose() == ident

    with pytest.raises(TypeError):
        Matrix.identity(True)
    with pytest.raises(ValueError):
        Matrix.identity(0)

    rect = Matrix([[1, 2, 3], [4, 5, 6]])
    assert rect.transpose() == Matrix([[1, 4], [2, 5], [3, 6]])

def test_determinant():
    assert math.isclose(Matrix([[7]]).determinant(), 7.0)
    assert math.isclose(Matrix([[1, 2], [3, 4]]).determinant(), -2.0)
    m3 = Matrix([[6, 1, 1], [4, -2, 5], [2, 8, 7]])
    assert math.isclose(m3.determinant(), -306.0)

    with pytest.raises(ValueError):
        Matrix([[1, 2, 3], [4, 5, 6]]).determinant()
    with pytest.raises(ValueError):
        Matrix.identity(4).determinant()


def test_equality():
    a = Matrix([[1.0, 2.0], [3.0, 4.0]])
    b = Matrix([[1.0, 2.0 + 1e-10], [3.0, 4.0]])
    assert a == b
    assert a != Matrix([[1.0, 2.0]])
    assert a != "not a matrix"

