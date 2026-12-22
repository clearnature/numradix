"""Standard ternary (base 3, digits 0-2) conversion helpers.

This module is the specialized API for base 3.  It does not implement
balanced ternary; see ``docs/SPEC.md`` for the exact grammar.
"""

from __future__ import annotations

from ._core import format as _format
from ._core import is_valid as _is_valid
from ._core import parse as _parse
from ._core import validate as _validate

BASE: int = 3
DIGITS: str = "012"

__all__ = ["BASE", "DIGITS", "format", "is_valid", "parse", "validate"]


def parse(text: str, *, strict: bool = True, max_digits: int | None = None) -> int:
    """Parse a standard ternary string and return an :class:`int`."""
    return _parse(text, BASE, strict=strict, max_digits=max_digits)


def validate(text: str, *, strict: bool = True, max_digits: int | None = None) -> None:
    """Validate a standard ternary string, raising ``NumeralError`` on failure."""
    _validate(text, BASE, strict=strict, max_digits=max_digits)


def is_valid(text: str, *, strict: bool = True, max_digits: int | None = None) -> bool:
    """Return whether ``text`` is a valid standard ternary string."""
    return _is_valid(text, BASE, strict=strict, max_digits=max_digits)


def format(value: int, *, group: int = 0, sep: str = "_") -> str:
    """Format an integer as a standard ternary string."""
    return _format(value, BASE, group=group, sep=sep)
