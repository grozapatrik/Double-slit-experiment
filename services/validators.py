"""Input validation utilities for the double-slit simulation parameters."""

import math
from typing import Union

Number = Union[int, float]


class ValidationError(ValueError):
    """Raised when a user-supplied simulation parameter is invalid."""


def parse_float(raw_value: Union[str, Number], name: str) -> float:
    """Parse and validate a raw input value into a finite float.

    Args:
        raw_value: Input from GUI or caller (string, int, or float; not bool).
        name: Human-readable parameter name for error messages.

    Returns:
        The parsed finite float value.

    Raises:
        ValidationError: If the value cannot be parsed or is not finite.
    """
    if isinstance(raw_value, bool):
        raise ValidationError(f"{name} must be a number, not a boolean.")

    if isinstance(raw_value, (int, float)):
        value = float(raw_value)
    elif isinstance(raw_value, str):
        text = raw_value.strip().replace(",", ".")
        if not text:
            raise ValidationError(f"{name} cannot be empty.")
        try:
            value = float(text)
        except ValueError as exc:
            raise ValidationError(f"{name} must be a valid number, got '{raw_value}'.") from exc
    else:
        raise ValidationError(f"{name} must be a number or numeric string.")

    if not math.isfinite(value):
        raise ValidationError(f"{name} must be a finite number.")
    return value

def validate_range(
    raw_value: Union[str, Number],
    name: str,
    min_value: float,
    max_value: float,
) -> float:
    """Parse a float and ensure it lies within [min_value, max_value]."""
    value = parse_float(raw_value, name)
    if value < min_value or value > max_value:
        raise ValidationError(
            f"{name} must be between {min_value} and {max_value}, got {value}."
        )
    return value

def validate_int_range(
    raw_value: Union[str, int],
    name: str,
    min_value: int,
    max_value: int,
) -> int:
    """Parse an integer and ensure it lies within [min_value, max_value]."""
    if isinstance(raw_value, bool):
        raise ValidationError(f"{name} must be an integer, not a boolean.")

    if isinstance(raw_value, int):
        value = raw_value
    elif isinstance(raw_value, str):
        text = raw_value.strip()
        if not text:
            raise ValidationError(f"{name} cannot be empty.")
        try:
            value = int(text)
        except ValueError as exc:
            raise ValidationError(f"{name} must be a valid integer, got '{raw_value}'.") from exc
    else:
        raise ValidationError(f"{name} must be an integer or integer string.")

    if value < min_value or value > max_value:
        raise ValidationError(
            f"{name} must be between {min_value} and {max_value}, got {value}."
        )
    return value

def validate_slit_geometry(slit_width: float, slit_separation: float) -> None:
    """Ensure the two slits do not overlap physically.

    Raises:
        ValidationError: If slit_width >= slit_separation.
    """
    if slit_width >= slit_separation:
        raise ValidationError(
            f"Slit width ({slit_width}) must be smaller than slit separation ({slit_separation})."
        )


