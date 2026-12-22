#!/usr/bin/env python3
"""Micro-benchmarks for numradix formatting and parsing.

Install the package first (``python -m pip install -e .``), then run:

    python benchmarks/bench.py --digits 2000
"""

from __future__ import annotations

import argparse
import sys
import time
from collections.abc import Callable

from numradix import base3, base12

_DIGITS3 = "012"
_DIGITS12 = "0123456789AB"


def naive_format(value: int, base: int, digits: str) -> str:
    """Simple per-digit reference implementation for comparison."""
    if value == 0:
        return "0"
    sign = "-" if value < 0 else ""
    number = abs(value)
    out: list[str] = []
    while number:
        number, remainder = divmod(number, base)
        out.append(digits[remainder])
    return sign + "".join(reversed(out))


def _time(label: str, func: Callable[[], object], number: int) -> float:
    func()  # Warm up caches / linecache.
    start = time.perf_counter()
    for _ in range(number):
        func()
    elapsed = time.perf_counter() - start
    per_call_ms = elapsed / number * 1000.0
    print(f"{label:<38} {per_call_ms:10.4f} ms/op")
    return per_call_ms


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--digits", type=int, default=2000, help="digits per test value")
    parser.add_argument("--number", type=int, default=5, help="timing repetitions")
    parser.add_argument("--limit", type=int, default=None, help="override sys int max str digits")
    args = parser.parse_args()
    if args.digits < 1:
        parser.error("--digits must be at least 1")
    if args.number < 1:
        parser.error("--number must be at least 1")

    if args.limit is not None and hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(args.limit)

    n3 = 3**args.digits - 1
    n12 = 12**args.digits - 1
    s3 = base3.format(n3)
    s12 = base12.format(n12)
    print(f"digits={args.digits}  repetitions={args.number}")
    print(f"base3 string length={len(s3)}, base12 string length={len(s12)}")
    print("-" * 56)

    _time(
        "format base3 (chunked)",
        lambda: base3.format(n3),
        args.number,
    )
    _time(
        "format base3 (naive)",
        lambda: naive_format(n3, 3, _DIGITS3),
        args.number,
    )
    _time(
        "format base12 (chunked)",
        lambda: base12.format(n12),
        args.number,
    )
    _time(
        "format base12 (naive)",
        lambda: naive_format(n12, 12, _DIGITS12),
        args.number,
    )

    # Parsing is subject to CPython's int_max_str_digits limit; skip the
    # comparison if this process cannot parse the prepared strings.
    try:
        int(s3, 3)
        int(s12, 12)
    except ValueError:
        print("skip parse benchmarks: raise --limit or lower --digits")
        return 0

    _time(
        "parse base3 (validation+int)",
        lambda: base3.parse(s3),
        args.number,
    )
    _time(
        "parse base3 (int only)",
        lambda: int(s3, 3),
        args.number,
    )
    _time(
        "parse base12 (validation+int)",
        lambda: base12.parse(s12),
        args.number,
    )
    _time(
        "parse base12 (int only)",
        lambda: int(s12, 12),
        args.number,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
