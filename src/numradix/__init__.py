"""numradix: standard ternary and duodecimal numerals for Python.

``numradix`` converts between Python :class:`int` values and numeral strings
in base 3 (digits 0-2) and base 12 (digits 0-9, A/B).  It is a pure-Python,
zero-dependency library; values remain ordinary Python integers.

Quick start::

    from numradix import base3, base12

    base3.parse("2102")                       # 65
    base3.format(65)                          # "2102"
    base12.parse("A5")                        # 125
    base12.format(125)                        # "A5"
    base12.format(125, unicode_digits=True)   # "\u218a5"

The top-level :func:`parse` and :func:`format` functions accept an explicit
base from 2 through 36.  ``base3`` and ``base12`` provide the checked,
specialized APIs.
"""

from __future__ import annotations

from . import base3, base12
from ._core import format, is_valid, parse, validate
from ._errors import NumeralError

__version__ = "0.1.0"

__all__ = [
    "NumeralError",
    "base12",
    "base3",
    "format",
    "is_valid",
    "parse",
    "validate",
]
