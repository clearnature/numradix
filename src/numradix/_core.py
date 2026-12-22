"""Core implementation shared by the base-3, base-12 and generic APIs.

The public functions in this module operate on Python's built-in ``int``:
values are never wrapped in custom classes.  Input validation is performed in
Python so that errors carry exact character positions.  Once a numeral has
been validated, conversion is delegated to CPython's C implementation of
``int(string, base)``.

Formatting is implemented with chunked division and small fixed-width lookup
tables, avoiding one Python ``divmod`` iteration per digit for base 3 and
base 12.
"""

from __future__ import annotations

import operator
from typing import Final

from ._errors import NumeralError

_MIN_BASE: Final[int] = 2
_MAX_BASE: Final[int] = 36
_ASCII_DIGITS: Final[str] = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
_UNICODE_DIGITS_12: Final[str] = "0123456789\u218a\u218b"  # digits 10 and 11

_ascii_values: list[int] = [-1] * 128
for _value, _char in enumerate(_ASCII_DIGITS):
    _ascii_values[ord(_char)] = _value
    _ascii_values[ord(_char.lower())] = _value
_ASCII_VALUES: Final[tuple[int, ...]] = tuple(_ascii_values)


def _build_fixed_table(base: int, width: int, digits: str) -> tuple[str, ...]:
    """Return strings for every ``0 <= n < base ** width`` padded to width."""
    table: list[str] = []
    for value in range(base**width):
        x = value
        chars = ["0"] * width
        for pos in range(width - 1, -1, -1):
            x, remainder = divmod(x, base)
            chars[pos] = digits[remainder]
        table.append("".join(chars))
    return tuple(table)


# A base-3 chunk holds 18 trits; 3**18 < 2**30, a single CPython limb on
# 64-bit builds.  Each chunk is split into three 6-trit groups.
_B3_CHUNK_BASE: Final[int] = 3**18
_B3_GROUP_BASE: Final[int] = 3**6
_B3_TABLE: Final[tuple[str, ...]] = _build_fixed_table(3, 6, "012")

# A base-12 chunk holds 8 digits; 12**8 < 2**30.  Each chunk is split into
# four 2-digit groups.  Tables are built for every supported display style.
_B12_CHUNK_BASE: Final[int] = 12**8
_B12_GROUP_BASE: Final[int] = 12**2
_B12_TABLES: Final[dict[str, tuple[str, ...]]] = {
    "upper": _build_fixed_table(12, 2, "0123456789AB"),
    "lower": _build_fixed_table(12, 2, "0123456789ab"),
    "unicode": _build_fixed_table(12, 2, _UNICODE_DIGITS_12),
}


def _error(message: str, *, position: int | None = None, digit: str | None = None) -> NumeralError:
    if position is not None:
        message = f"{message} (position {position})"
    return NumeralError(message, position=position, digit=digit)


def _check_base(base: int) -> None:
    if isinstance(base, bool) or not isinstance(base, int):
        raise TypeError("base must be an integer")
    if base < _MIN_BASE or base > _MAX_BASE:
        raise ValueError(f"base must be between {_MIN_BASE} and {_MAX_BASE}")


def _check_bool(name: str, value: bool) -> None:
    if not isinstance(value, bool):
        raise TypeError(f"{name} must be a bool")


def _check_max_digits(max_digits: int | None) -> None:
    if max_digits is None:
        return
    if isinstance(max_digits, bool) or not isinstance(max_digits, int):
        raise TypeError("max_digits must be an integer or None")
    if max_digits < 1:
        raise ValueError("max_digits must be at least 1")


def _check_group(group: int) -> None:
    if isinstance(group, bool) or not isinstance(group, int):
        raise TypeError("group must be an integer")
    if group < 0:
        raise ValueError("group must be non-negative")


def _check_sep(sep: str, group: int) -> None:
    if not isinstance(sep, str):
        raise TypeError("sep must be a string")
    if group > 0 and sep == "":
        raise ValueError("sep must be non-empty when grouping is enabled")


def _char_value(ch: str, base: int, allow_unicode_digits: bool) -> int | None:
    code = ord(ch)
    if code < 128:
        value = _ASCII_VALUES[code]
        if 0 <= value < base:
            return value
        return None
    if allow_unicode_digits and base == 12:
        if ch == "\u218a":
            return 10
        if ch == "\u218b":
            return 11
    return None


def _prepare_numeral(
    text: str,
    base: int,
    *,
    strict: bool,
    allow_unicode_digits: bool,
    max_digits: int | None,
) -> str:
    """Validate input and return a sign + uppercase ASCII digit string."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    _check_base(base)
    _check_bool("strict", strict)
    _check_bool("allow_unicode_digits", allow_unicode_digits)
    _check_max_digits(max_digits)
    if allow_unicode_digits and base != 12:
        raise ValueError("allow_unicode_digits is only supported for base 12")

    if strict:
        s = text
        offset = 0
        if s == "":
            raise _error("empty numeral", position=0)
    else:
        stripped = text.strip()
        if stripped == "":
            raise _error("empty numeral", position=0)
        offset = len(text) - len(text.lstrip())
        s = stripped

    length = len(s)
    index = 0
    sign = ""
    if s[0] in "+-":
        if s[0] == "-":
            sign = "-"
        index = 1
        if index == length:
            raise _error("missing digits after sign", position=offset + index - 1)

    chars: list[str] = []
    digit_count = 0
    prev_was_digit = False

    while index < length:
        ch = s[index]
        if ch == "_":
            if strict:
                raise _error(
                    "underscores are not allowed in strict mode",
                    position=offset + index,
                    digit=ch,
                )
            if not prev_was_digit:
                raise _error(
                    "underscore must be between digits",
                    position=offset + index,
                    digit=ch,
                )
            prev_was_digit = False
            index += 1
            continue

        value = _char_value(ch, base, allow_unicode_digits)
        if value is None:
            raise _error(
                f"invalid digit {ch!r} for base {base}",
                position=offset + index,
                digit=ch,
            )

        chars.append(_ASCII_DIGITS[value])
        digit_count += 1
        if max_digits is not None and digit_count > max_digits:
            raise _error(
                f"numeral has more than {max_digits} digits",
                position=offset + index,
                digit=ch,
            )
        prev_was_digit = True
        index += 1

    if not chars:
        raise _error("numeral contains no digits", position=offset + index)
    if not prev_was_digit:
        raise _error(
            "underscore must be between digits",
            position=offset + length - 1,
            digit="_",
        )

    return sign + "".join(chars)


def parse(
    text: str,
    base: int,
    *,
    strict: bool = True,
    allow_unicode_digits: bool = False,
    max_digits: int | None = None,
) -> int:
    """Parse a numeral string in ``base`` and return an :class:`int`.

    See :mod:`numradix` and ``docs/SPEC.md`` for the accepted grammar.
    Raises :class:`NumeralError` on invalid input and :class:`TypeError` for
    non-string ``text`` or a non-integer ``base``.
    """
    prepared = _prepare_numeral(
        text,
        base,
        strict=strict,
        allow_unicode_digits=allow_unicode_digits,
        max_digits=max_digits,
    )
    try:
        return int(prepared, base)
    except ValueError as exc:
        # The syntax is already validated, so this normally means CPython's
        # int_max_str_digits limit rejected a very long non-binary numeral.
        raise NumeralError(f"cannot convert numeral to int: {exc}") from None


def validate(
    text: str,
    base: int,
    *,
    strict: bool = True,
    allow_unicode_digits: bool = False,
    max_digits: int | None = None,
) -> None:
    """Validate a numeral, raising :class:`NumeralError` if it is malformed.

    This checks syntax and ``max_digits`` only.  A syntactically valid numeral
    can still fail :func:`parse` if CPython's ``int_max_str_digits`` limit is
    exceeded.
    """
    _prepare_numeral(
        text,
        base,
        strict=strict,
        allow_unicode_digits=allow_unicode_digits,
        max_digits=max_digits,
    )


def is_valid(
    text: str,
    base: int,
    *,
    strict: bool = True,
    allow_unicode_digits: bool = False,
    max_digits: int | None = None,
) -> bool:
    """Return ``True`` if ``text`` is a valid numeral for ``base``.

    Type errors and invalid base/option values are not swallowed.
    """
    try:
        _prepare_numeral(
            text,
            base,
            strict=strict,
            allow_unicode_digits=allow_unicode_digits,
            max_digits=max_digits,
        )
    except NumeralError:
        return False
    return True


def _format_base3_magnitude(n: int) -> str:
    if n == 0:
        return "0"
    chunks: list[str] = []
    while n:
        n, remainder = divmod(n, _B3_CHUNK_BASE)
        remainder, group0 = divmod(remainder, _B3_GROUP_BASE)
        remainder, group1 = divmod(remainder, _B3_GROUP_BASE)
        group2 = remainder
        chunks.append(_B3_TABLE[group2] + _B3_TABLE[group1] + _B3_TABLE[group0])
    return "".join(reversed(chunks)).lstrip("0") or "0"


def _format_base12_magnitude(n: int, table: tuple[str, ...]) -> str:
    if n == 0:
        return "0"
    chunks: list[str] = []
    while n:
        n, remainder = divmod(n, _B12_CHUNK_BASE)
        remainder, group0 = divmod(remainder, _B12_GROUP_BASE)
        remainder, group1 = divmod(remainder, _B12_GROUP_BASE)
        remainder, group2 = divmod(remainder, _B12_GROUP_BASE)
        group3 = remainder
        chunks.append(
            table[group3] + table[group2] + table[group1] + table[group0]
        )
    return "".join(reversed(chunks)).lstrip("0") or "0"


def _format_generic_magnitude(n: int, base: int, digits: str) -> str:
    if n == 0:
        return "0"
    chunks: list[str] = []
    while n:
        n, remainder = divmod(n, base)
        chunks.append(digits[remainder])
    return "".join(reversed(chunks))


def _group_digits(digits: str, group: int, sep: str) -> str:
    if group <= 0 or len(digits) <= group:
        return digits
    first = len(digits) % group or group
    parts = [digits[:first]]
    for index in range(first, len(digits), group):
        parts.append(digits[index : index + group])
    return sep.join(parts)


def format(
    value: int,
    base: int,
    *,
    upper: bool = True,
    unicode_digits: bool = False,
    group: int = 0,
    sep: str = "_",
) -> str:
    """Format an integer in ``base`` and return its numeral string.

    ``upper`` controls letter case for bases above 10.  ``unicode_digits`` is
    only valid for base 12 and selects ``\u218a`` / ``\u218b`` for 10 / 11.
    ``group`` inserts ``sep`` every ``group`` digits from the right; canonical
    output is ungrouped (``group=0``).
    """
    _check_base(base)
    _check_bool("upper", upper)
    _check_bool("unicode_digits", unicode_digits)
    _check_group(group)
    _check_sep(sep, group)
    if unicode_digits and base != 12:
        raise ValueError("unicode_digits is only supported for base 12")

    number = operator.index(value)
    sign = ""
    if number < 0:
        sign = "-"
        magnitude = -number
    else:
        magnitude = number

    if base == 3:
        digits = _format_base3_magnitude(magnitude)
    elif base == 12:
        if unicode_digits:
            table = _B12_TABLES["unicode"]
        elif upper:
            table = _B12_TABLES["upper"]
        else:
            table = _B12_TABLES["lower"]
        digits = _format_base12_magnitude(magnitude, table)
    else:
        digit_chars = _ASCII_DIGITS if upper else _ASCII_DIGITS.lower()
        digits = _format_generic_magnitude(magnitude, base, digit_chars)

    if group > 0:
        digits = _group_digits(digits, group, sep)
    return sign + digits


__all__ = ["format", "is_valid", "parse", "validate"]
