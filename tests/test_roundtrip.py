"""Property-style round-trip tests using only the standard library."""

from __future__ import annotations

import random
import unittest

from numradix import base3, base12


class TestRoundTrip(unittest.TestCase):
    def test_random_integers(self) -> None:
        rng = random.Random(0x5EED)
        for _ in range(200):
            bits = rng.randint(0, 1200)
            value = rng.getrandbits(bits)
            if rng.random() < 0.5:
                value = -value

            s3 = base3.format(value)
            self.assertEqual(base3.parse(s3), value)
            self.assertEqual(base3.format(base3.parse(s3)), s3)

            s12 = base12.format(value)
            self.assertEqual(base12.parse(s12), value)
            self.assertEqual(base12.format(base12.parse(s12)), s12)

            s12u = base12.format(value, unicode_digits=True)
            self.assertEqual(base12.parse(s12u, allow_unicode_digits=True), value)

            self.assertEqual(base3.parse(base3.format(value, group=3), strict=False), value)
            self.assertEqual(base12.parse(base12.format(value, group=2), strict=False), value)

    def test_random_digit_strings(self) -> None:
        rng = random.Random(0xC0FFEE)
        for _ in range(200):
            length = rng.randint(1, 400)
            s3 = "".join(rng.choice("012") for _ in range(length))
            value = base3.parse(s3)
            self.assertEqual(base3.format(value), s3.lstrip("0") or "0")

            s12 = "".join(rng.choice("0123456789AB") for _ in range(length))
            value = base12.parse(s12)
            self.assertEqual(base12.format(value), s12.lstrip("0") or "0")
            self.assertEqual(base12.parse(s12.lower()), value)

    def test_known_large_boundaries(self) -> None:
        for digits3 in (18, 19, 36, 2000):
            value = 3**digits3 - 1
            self.assertEqual(base3.format(value), "2" * digits3)
            self.assertEqual(base3.parse("2" * digits3), value)

        for digits12 in (8, 9, 16, 1000):
            value = 12**digits12 - 1
            self.assertEqual(base12.format(value), "B" * digits12)
            self.assertEqual(base12.parse("B" * digits12), value)

    def test_sign_and_zero(self) -> None:
        for text in ("0", "-0", "+0", "000", "-000"):
            self.assertEqual(base3.parse(text), 0)
            self.assertEqual(base3.format(base3.parse(text)), "0")
        for text in ("0", "-0", "+0", "000", "-000"):
            self.assertEqual(base12.parse(text), 0)
            self.assertEqual(base12.format(base12.parse(text)), "0")


if __name__ == "__main__":
    unittest.main()
