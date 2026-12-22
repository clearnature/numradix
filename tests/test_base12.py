"""Tests for the specialized standard duodecimal (base 12) API."""

from __future__ import annotations

import unittest

from numradix import NumeralError, base12

UNICODE_TEN = "\u218a"
UNICODE_ELEVEN = "\u218b"


class TestBase12Parse(unittest.TestCase):
    def test_parse_ascii_values(self) -> None:
        cases = {
            "0": 0,
            "9": 9,
            "A": 10,
            "a": 10,
            "B": 11,
            "b": 11,
            "10": 12,
            "12": 14,
            "A5": 125,
            "86A": 1234,
            "+1B": 23,
            "-A5": -125,
            "-0": 0,
            "000A": 10,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(base12.parse(text), expected)

    def test_parse_unicode_values(self) -> None:
        self.assertEqual(base12.parse(f"{UNICODE_TEN}5", allow_unicode_digits=True), 125)
        self.assertEqual(base12.parse(UNICODE_ELEVEN, allow_unicode_digits=True), 11)
        self.assertEqual(base12.parse(f"-a{UNICODE_TEN}", allow_unicode_digits=True), -130)
        self.assertEqual(
            base12.parse(f" 8_6{UNICODE_TEN} ", strict=False, allow_unicode_digits=True),
            1234,
        )
        with self.assertRaises(NumeralError) as cm:
            base12.parse(f"{UNICODE_TEN}5")
        self.assertEqual(cm.exception.position, 0)
        self.assertEqual(cm.exception.digit, UNICODE_TEN)

    def test_invalid_strict_inputs(self) -> None:
        cases = [
            ("", 0, None),
            ("-", 0, None),
            ("+", 0, None),
            ("C", 0, "C"),
            ("c", 0, "c"),
            ("G", 0, "G"),
            ("1 2", 1, " "),
            (" A5", 0, " "),
            ("A5 ", 2, " "),
            ("A_5", 1, "_"),
            ("0x10", 1, "x"),
        ]
        for text, position, digit in cases:
            with self.subTest(text=text):
                with self.assertRaises(NumeralError) as cm:
                    base12.parse(text)
                exc = cm.exception
                self.assertEqual(exc.position, position)
                self.assertEqual(exc.digit, digit)

    def test_lenient_inputs(self) -> None:
        cases = {
            " a_5 ": 125,
            "  -8_6A  ": -1234,
            "+B": 11,
            "  12_": None,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                if expected is None:
                    with self.assertRaises(NumeralError):
                        base12.parse(text, strict=False)
                else:
                    self.assertEqual(base12.parse(text, strict=False), expected)

    def test_lenient_errors(self) -> None:
        cases = [
            ("_A5", 0, "_"),
            ("A5_", 2, "_"),
            ("A__5", 2, "_"),
            ("A_ 5", 2, " "),
            ("A 5", 1, " "),
            ("- A5", 1, " "),
            ("  A5z", 4, "z"),
            ("   ", 0, None),
        ]
        for text, position, digit in cases:
            with self.subTest(text=text):
                with self.assertRaises(NumeralError) as cm:
                    base12.parse(text, strict=False)
                self.assertEqual(cm.exception.position, position)
                self.assertEqual(cm.exception.digit, digit)

    def test_max_digits(self) -> None:
        self.assertEqual(base12.parse("A5", max_digits=2), 125)
        self.assertEqual(base12.parse("  -A_5 ", strict=False, max_digits=2), -125)
        self.assertEqual(
            base12.parse(f"{UNICODE_TEN}5", allow_unicode_digits=True, max_digits=2),
            125,
        )
        with self.assertRaises(NumeralError) as cm:
            base12.parse("A5", max_digits=1)
        self.assertEqual(cm.exception.position, 1)
        self.assertEqual(cm.exception.digit, "5")
        with self.assertRaises(NumeralError):
            base12.parse(f"{UNICODE_TEN}5", allow_unicode_digits=True, max_digits=1)
        with self.assertRaises(ValueError):
            base12.parse("A", max_digits=0)

    def test_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            base12.parse(125)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            base12.parse("A5", allow_unicode_digits="yes")  # type: ignore[arg-type]


class TestBase12Format(unittest.TestCase):
    def test_format_ascii_values(self) -> None:
        cases = {
            0: "0",
            9: "9",
            10: "A",
            11: "B",
            12: "10",
            144: "100",
            125: "A5",
            1234: "86A",
            -125: "-A5",
            12**8 - 1: "B" * 8,
            12**8: "1" + "0" * 8,
            -(12**16): "-1" + "0" * 16,
        }
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(base12.format(value), expected)

    def test_format_case(self) -> None:
        self.assertEqual(base12.format(1234, upper=False), "86a")
        self.assertEqual(base12.format(125, upper=False), "a5")
        self.assertEqual(base12.format(-125, upper=False), "-a5")
        self.assertEqual(base12.format(0, upper=False), "0")

    def test_format_unicode(self) -> None:
        self.assertEqual(base12.format(125, unicode_digits=True), f"{UNICODE_TEN}5")
        self.assertEqual(base12.format(1234, unicode_digits=True), f"86{UNICODE_TEN}")
        self.assertEqual(base12.format(-125, unicode_digits=True), f"-{UNICODE_TEN}5")
        self.assertEqual(base12.format(125, unicode_digits=True, upper=False), f"{UNICODE_TEN}5")
        self.assertEqual(base12.format(1234, unicode_digits=True, group=2), f"8_6{UNICODE_TEN}")

    def test_grouping(self) -> None:
        self.assertEqual(base12.format(1234, group=2), "8_6A")
        self.assertEqual(base12.format(1234, group=2, sep=":"), "8:6A")
        self.assertEqual(base12.format(1234, group=1), "8_6_A")
        self.assertEqual(base12.format(1234, group=4), "86A")
        self.assertEqual(base12.format(-1234, group=2), "-8_6A")
        self.assertEqual(base12.format(0, group=1), "0")

    def test_format_errors(self) -> None:
        with self.assertRaises(TypeError):
            base12.format("125")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            base12.format(125.0)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            base12.format(125, group=-1)
        with self.assertRaises(TypeError):
            base12.format(125, group=True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            base12.format(125, group=2, sep="")
        with self.assertRaises(TypeError):
            base12.format(125, group=2, sep=1)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            base12.format(125, unicode_digits="yes")  # type: ignore[arg-type]

    def test_validate_and_is_valid(self) -> None:
        self.assertIsNone(base12.validate("A5"))
        self.assertIsNone(base12.validate(f"{UNICODE_TEN}5", allow_unicode_digits=True))
        self.assertTrue(base12.is_valid("a5"))
        self.assertTrue(base12.is_valid(" A_5 ", strict=False))
        self.assertTrue(base12.is_valid(f"{UNICODE_TEN}5", allow_unicode_digits=True))
        self.assertFalse(base12.is_valid(f"{UNICODE_TEN}5"))
        self.assertFalse(base12.is_valid("C"))
        self.assertFalse(base12.is_valid("A_5"))
        with self.assertRaises(NumeralError):
            base12.validate("C")
        with self.assertRaises(TypeError):
            base12.is_valid(125)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
