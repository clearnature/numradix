# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-22

### Added

- Standard ternary (base 3) parsing, validation and formatting via `numradix.base3`.
- Standard duodecimal (base 12) parsing, validation and formatting via
  `numradix.base12`, including optional Unicode digits `↊` / `↋` for 10 / 11.
- Generic `parse`, `format`, `validate` and `is_valid` functions for bases 2–36.
- Strict and lenient input modes, optional `max_digits` protection, digit
  grouping, `NumeralError` with error position and offending digit.
- Chunked formatting fast paths for base 3 (18 digits per division) and base 12
  (8 digits per division).
- Unit tests, benchmarks, specification and CI skeleton.
