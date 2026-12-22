"""Tests for the generic parse/format/validate/is_valid API."""

from __future__ import annotations

import unittest

import numradix
from numradix import NumeralError, base3, base12, format, is_valid, parse, validate


class TestGenericApi(unittest.TestCase):
    def test_parse_generic_bases(self) -> None:
        cases = [
            ("101", 2, 5),
            ("777", 8, 511),
            ("255", 10, 255),
            ("ff", 16, 255),
            ("FF", 16, 255),
            ("z", 36, 35),
            ("Z", 36, 35),
        ]
        for text, base, expected in cases:
            with self.subTest(text=text, base=base):
                self.assertEqual(parse(text, base), expected)

    def test_format_generic_bases(self) -> None:
        cases = [
            (5, 2, "101"),
            (511, 8, "777"),
            (255, 10, "255"),
            (255, 16, "FF"),
            (35, 36, "Z"),
        ]
        for value, base, expected in cases:
            with self.subTest(value=value, base=base):
                self.assertEqual(format(value, base), expected)
        self.assertEqual(format(255, 16, upper=False), "ff")
        self.assertEqual(format(35, 36, upper=False), "z")

    def test_generic_matches_specialized(self) -> None:
        self.assertEqual(parse("2102", 3), base3.parse("2102"))
        self.assertEqual(format(65, 3), base3.format(65))
        self.assertEqual(parse("A5", 12), base12.parse("A5"))
        self.assertEqual(format(125, 12), base12.format(125))
        self.assertEqual(parse("\u218a5", 12, allow_unicode_digits=True), 125)
        self.assertEqual(format(125, 12, unicode_digits=True), "\u218a5")
        self.assertEqual(format(1234, 12, upper=False), "86a")
        self.assertEqual(parse("86a", 12), 1234)

    def test_generic_grouping(self) -> None:
        self.assertEqual(format(0x1234, 16, group=2), "12_34")
        self.assertEqual(format(0x1234, 16, group=4), "1234")
        self.assertEqual(format(1234, 12, group=2, sep=":"), "8:6A")
        self.assertEqual(format(-1234, 16, group=2, sep=" "), "-4 D2")
        self.assertEqual(format(5, 2, group=1), "1_0_1")

    def test_invalid_base_and_options(self) -> None:
        for base in (0, 1, 37, -3):
            with self.subTest(base=base):
                with self.assertRaises(ValueError):
                    parse("10", base)
                with self.assertRaises(ValueError):
                    format(10, base)
        for base in (2.5, "3", None, True):
            with self.subTest(base=base):
                with self.assertRaises(TypeError):
                    parse("10", base)  # type: ignore[arg-type]
                with self.assertRaises(TypeError):
                    format(10, base)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            parse("10", 16, allow_unicode_digits=True)
        with self.assertRaises(ValueError):
            format(10, 16, unicode_digits=True)
        with self.assertRaises(ValueError):
            parse("10", 3, allow_unicode_digits=True)
        with self.assertRaises(ValueError):
            format(10, 3, unicode_digits=True)

    def test_validate_and_is_valid_generic(self) -> None:
        self.assertIsNone(validate("FF", 16))
        self.assertTrue(is_valid("FF", 16))
        self.assertTrue(is_valid(" ff ", 16, strict=False))
        self.assertFalse(is_valid("FG", 16))
        self.assertFalse(is_valid("F F", 16))
        self.assertFalse(is_valid("FF", 16, max_digits=1))
        with self.assertRaises(NumeralError):
            validate("FG", 16)
        with self.assertRaises(ValueError):
            is_valid("10", 37)
        with self.assertRaises(TypeError):
            is_valid(10, 16)  # type: ignore[arg-type]

    def test_public_api_exports(self) -> None:
        self.assertEqual(numradix.__version__, "0.1.0")
        for name in ("NumeralError", "base3", "base12", "parse", "format", "validate", "is_valid"):
            self.assertIn(name, numradix.__all__)
            self.assertTrue(hasattr(numradix, name))
        self.assertEqual(base3.BASE, 3)
        self.assertEqual(base3.DIGITS, "012")
        self.assertEqual(base12.BASE, 12)
        self.assertEqual(base12.DIGITS, "0123456789AB")
        self.assertEqual(base12.UNICODE_DIGITS, "0123456789\u218a\u218b")
        with self.assertRaises(TypeError):
            parse("10")  # type: ignore[call-arg]
        with self.assertRaises(TypeError):
            format(10)  # type: ignore[call-arg]


if __name__ == "__main__":
    unittest.main()
