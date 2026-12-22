"""Tests for the specialized standard ternary (base 3) API."""

from __future__ import annotations

import unittest

from numradix import NumeralError, base3


class TestBase3Parse(unittest.TestCase):
    def test_parse_values(self) -> None:
        cases = {
            "0": 0,
            "1": 1,
            "2": 2,
            "10": 3,
            "12": 5,
            "2102": 65,
            "22222": 242,
            "00012": 5,
            "+12": 5,
            "-12": -5,
            "-0": 0,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(base3.parse(text), expected)

    def test_invalid_strict_inputs(self) -> None:
        cases = [
            ("", 0, None),
            ("-", 0, None),
            ("+", 0, None),
            ("3", 0, "3"),
            ("12a", 2, "a"),
            ("1 2", 1, " "),
            (" 12", 0, " "),
            ("12 ", 2, " "),
            ("1_0", 1, "_"),
            ("0b10", 1, "b"),
        ]
        for text, position, digit in cases:
            with self.subTest(text=text):
                with self.assertRaises(NumeralError) as cm:
                    base3.parse(text)
                exc = cm.exception
                self.assertIsInstance(exc, ValueError)
                self.assertEqual(exc.position, position)
                self.assertEqual(exc.digit, digit)

    def test_lenient_inputs(self) -> None:
        cases = {
            " 12 ": 5,
            "1_2": 5,
            "  -1_2  ": -5,
            "+1_0": 3,
            "0_012": 5,
            "  +0  ": 0,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(base3.parse(text, strict=False), expected)

    def test_lenient_errors(self) -> None:
        cases = [
            ("_12", 0, "_"),
            ("12_", 2, "_"),
            ("1__2", 2, "_"),
            ("1_ 2", 2, " "),
            ("1 2", 1, " "),
            ("- 12", 1, " "),
            ("  12x", 4, "x"),
            ("   ", 0, None),
        ]
        for text, position, digit in cases:
            with self.subTest(text=text):
                with self.assertRaises(NumeralError) as cm:
                    base3.parse(text, strict=False)
                self.assertEqual(cm.exception.position, position)
                self.assertEqual(cm.exception.digit, digit)

    def test_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            base3.parse(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            base3.parse("12", strict="yes")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            base3.parse("12", max_digits=True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            base3.parse("12", max_digits="2")  # type: ignore[arg-type]

    def test_max_digits(self) -> None:
        self.assertEqual(base3.parse("12", max_digits=2), 5)
        self.assertEqual(base3.parse("  -1_2  ", strict=False, max_digits=2), -5)
        with self.assertRaises(NumeralError) as cm:
            base3.parse("12", max_digits=1)
        self.assertEqual(cm.exception.position, 1)
        self.assertEqual(cm.exception.digit, "2")
        with self.assertRaises(NumeralError):
            base3.parse("1_2", strict=False, max_digits=1)
        with self.assertRaises(ValueError):
            base3.parse("1", max_digits=0)
        with self.assertRaises(ValueError):
            base3.parse("1", max_digits=-1)


class TestBase3Format(unittest.TestCase):
    def test_format_values(self) -> None:
        cases = {
            0: "0",
            1: "1",
            2: "2",
            3: "10",
            5: "12",
            65: "2102",
            -65: "-2102",
            242: "22222",
            3**18 - 1: "2" * 18,
            3**18: "1" + "0" * 18,
            -(3**36): "-1" + "0" * 36,
        }
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(base3.format(value), expected)

    def test_grouping(self) -> None:
        self.assertEqual(base3.format(65, group=3), "2_102")
        self.assertEqual(base3.format(65, group=3, sep=" "), "2 102")
        self.assertEqual(base3.format(65, group=4), "2102")
        self.assertEqual(base3.format(65, group=5), "2102")
        self.assertEqual(base3.format(65, group=1), "2_1_0_2")
        self.assertEqual(base3.format(-65, group=3), "-2_102")
        self.assertEqual(base3.format(0, group=1), "0")

    def test_format_errors(self) -> None:
        with self.assertRaises(TypeError):
            base3.format("65")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            base3.format(65.0)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            base3.format(65, group=-1)
        with self.assertRaises(TypeError):
            base3.format(65, group=True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            base3.format(65, group="3")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            base3.format(65, group=2, sep="")
        with self.assertRaises(TypeError):
            base3.format(65, group=2, sep=1)  # type: ignore[arg-type]

    def test_validate_and_is_valid(self) -> None:
        self.assertIsNone(base3.validate("2102"))
        self.assertIsNone(base3.validate("2102", max_digits=4))
        self.assertTrue(base3.is_valid("2102"))
        self.assertTrue(base3.is_valid(" 2_1_0_2 ", strict=False))
        self.assertFalse(base3.is_valid("2103"))
        self.assertFalse(base3.is_valid("2_1_0_2"))
        self.assertFalse(base3.is_valid("2102", max_digits=3))
        with self.assertRaises(NumeralError):
            base3.validate("2103")
        with self.assertRaises(TypeError):
            base3.is_valid(2102)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
