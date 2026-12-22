"""Tests for CPython's int_max_str_digits limit interaction."""

from __future__ import annotations

import sys
import unittest

from numradix import NumeralError, base3, base12


@unittest.skipUnless(hasattr(sys, "set_int_max_str_digits"), "requires Python 3.11+")
class TestIntMaxStrDigits(unittest.TestCase):
    def test_limit_can_be_raised_or_disabled_by_caller(self) -> None:
        old = sys.get_int_max_str_digits()
        try:
            sys.set_int_max_str_digits(640)
            self.assertEqual(base3.parse("1" * 640), int("1" * 640, 3))
            with self.assertRaises(NumeralError) as cm:
                base3.parse("1" * 641)
            self.assertIsNone(cm.exception.position)
            self.assertIn("limit", str(cm.exception))

            with self.assertRaises(NumeralError):
                base12.parse("1" * 641)

            # The library never mutates the global limit; callers opt out.
            sys.set_int_max_str_digits(0)
            self.assertEqual(base3.parse("1" * 1000), int("1" * 1000, 3))
            self.assertEqual(base12.parse("1" * 1000), int("1" * 1000, 12))
        finally:
            sys.set_int_max_str_digits(old)


if __name__ == "__main__":
    unittest.main()
