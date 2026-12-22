"""Exception types for :mod:`numradix`."""

from __future__ import annotations

__all__ = ["NumeralError"]


class NumeralError(ValueError):
    """Raised when a numeral is malformed or cannot be converted.

    Attributes:
        position: Zero-based character offset in the original input where the
            error was detected, if known.
        digit: The offending character, if there is one.
    """

    def __init__(
        self,
        message: str,
        *,
        position: int | None = None,
        digit: str | None = None,
    ) -> None:
        self.position = position
        self.digit = digit
        super().__init__(message)
