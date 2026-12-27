"""Offline Semantic Version parser and comparator range checker."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from functools import total_ordering

_VERSION = re.compile(
    r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)
_COMPARATOR = re.compile(r"^(<=|>=|<|>|=)?\s*(.+)$")


class SemVerError(ValueError):
    """Input is not a valid complete SemVer version or supported range."""


def _parse_integer(value: str) -> int:
    """Convert ASCII decimal digits without Python's string-digit limit."""
    first_width = len(value) % 9 or 9
    number = int(value[:first_width])
    for start in range(first_width, len(value), 9):
        chunk = value[start:start + 9]
        number = number * (10 ** len(chunk)) + int(chunk)
    return number


@total_ordering
@dataclass(frozen=True)
class Version:
    major: int
    minor: int
    patch: int
    prerelease: tuple[str, ...] = ()
    build: str = ""

    @classmethod
    def parse(cls, value: str) -> "Version":
        match = _VERSION.fullmatch(value.strip())
        if not match:
            raise SemVerError(f"invalid semantic version: {value!r}")
        major, minor, patch = (_parse_integer(match.group(i)) for i in (1, 2, 3))
        prerelease = tuple(match.group(4).split(".")) if match.group(4) else ()
        for item in prerelease:
            if item.isdigit() and len(item) > 1 and item.startswith("0"):
                raise SemVerError("numeric prerelease identifiers cannot have leading zeroes")
        return cls(major, minor, patch, prerelease, match.group(5) or "")

    def _precedence(self):
        if not self.prerelease:
            pre_key = (1, ())
        else:
            items = tuple((0, (len(x), x)) if x.isdigit() else (1, x) for x in self.prerelease)
            pre_key = (0, items)
        return (self.major, self.minor, self.patch, pre_key)

    def __eq__(self, other):
        if not isinstance(other, Version):
            return NotImplemented
        return self._precedence() == other._precedence()

    def __hash__(self):
        return hash(self._precedence())

    def __lt__(self, other):
        if not isinstance(other, Version):
            return NotImplemented
        return self._precedence() < other._precedence()


def matches(version_text: str, range_text: str) -> bool:
    version = Version.parse(version_text)
    parts = range_text.split()
    if not parts:
        raise SemVerError("range must contain at least one comparator")
    for part in parts:
        match = _COMPARATOR.fullmatch(part)
        if not match:
            raise SemVerError(f"invalid comparator: {part!r}")
        operator, bound_text = match.group(1) or "=", match.group(2)
        bound = Version.parse(bound_text)
        # SemVer prerelease versions are excluded unless a comparator for the
        # same core version explicitly names a prerelease.
        if version.prerelease and not any(
            Version.parse(m.group(2)).prerelease
            and (Version.parse(m.group(2)).major, Version.parse(m.group(2)).minor, Version.parse(m.group(2)).patch)
            == (version.major, version.minor, version.patch)
            for token in parts if (m := _COMPARATOR.fullmatch(token))
        ):
            return False
        if operator == "=" and version != bound:
            return False
        if operator == "<" and not version < bound:
            return False
        if operator == "<=" and version > bound:
            return False
        if operator == ">" and not version > bound:
            return False
        if operator == ">=" and version < bound:
            return False
    return True


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check a version against space-separated SemVer comparators.")
    parser.add_argument("version", help="complete MAJOR.MINOR.PATCH version")
    parser.add_argument("range", help="comparators such as '>=1.2.0 <2.0.0'")
    args = parser.parse_args(argv)
    try:
        result = matches(args.version, args.range)
    except SemVerError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps({"ok": True, "version": args.version, "range": args.range, "matches": result}))
    return 0 if result else 1


if __name__ == "__main__":
    sys.exit(main())
