"""Standard duodecimal (base 12, digits 0-9 A/B) conversion helpers.

By default the ASCII digits ``A`` and ``B`` represent 10 and 11.  If
``allow_unicode_digits`` (parsing) or ``unicode_digits`` (formatting) is
enabled, the Unicode turned-digit glyphs ``\u218a`` and ``\u218b`` are used
instead for 10 and 11.
"""

from __future__ import annotations

from ._core import format as _format
from ._core import is_valid as _is_valid
from ._core import parse as _parse
from ._core import validate as _validate

BASE: int = 12
DIGITS: str = "0123456789AB"
UNICODE_DIGITS: str = "0123456789\u218a\u218b"

__all__ = ["BASE", "DIGITS", "UNICODE_DIGITS", "format", "is_valid", "parse", "validate"]


def parse(
    text: str,
    *,
    strict: bool = True,
    allow_unicode_digits: bool = False,
    max_digits: int | None = None,
) -> int:
    """Parse a standard duodecimal string and return an :class:`int`."""
    return _parse(
        text,
        BASE,
        strict=strict,
        allow_unicode_digits=allow_unicode_digits,
        max_digits=max_digits,
    )


def validate(
    text: str,
    *,
    strict: bool = True,
    allow_unicode_digits: bool = False,
    max_digits: int | None = None,
) -> None:
    """Validate a standard duodecimal string, raising ``NumeralError`` on failure."""
    _validate(
        text,
        BASE,
        strict=strict,
        allow_unicode_digits=allow_unicode_digits,
        max_digits=max_digits,
    )


def is_valid(
    text: str,
    *,
    strict: bool = True,
    allow_unicode_digits: bool = False,
    max_digits: int | None = None,
) -> bool:
    """Return whether ``text`` is a valid standard duodecimal string."""
    return _is_valid(
        text,
        BASE,
        strict=strict,
        allow_unicode_digits=allow_unicode_digits,
        max_digits=max_digits,
    )


def format(
    value: int,
    *,
    upper: bool = True,
    unicode_digits: bool = False,
    group: int = 0,
    sep: str = "_",
) -> str:
    """Format an integer as a standard duodecimal string."""
    return _format(
        value,
        BASE,
        upper=upper,
        unicode_digits=unicode_digits,
        group=group,
        sep=sep,
    )
