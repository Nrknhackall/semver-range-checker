# SemVer Range Checker

An offline, dependency-free command-line tool that checks a complete Semantic Version against space-separated comparator constraints.

## Requirements

- Python 3.11 or later
- No package installation and no network access

## Usage

```powershell
py semver_range_checker.py 1.5.0 ">=1.2.0 <2.0.0"
```

The output is JSON. Exit codes are `0` for a match, `1` for a valid non-match, and `2` for invalid version or range input.

Supported operators are `=`, `<`, `<=`, `>`, and `>=`; an omitted operator means exact equality. Multiple comparators are ANDed. Versions must include major, minor, and patch. Build metadata is ignored for precedence. Prerelease versions are excluded unless a comparator explicitly refers to a prerelease with the same major, minor, and patch. Wildcards, caret/tilde syntax, partial versions, and OR expressions are not supported.

## Tests

```powershell
py -3.12 -m unittest discover -s tests -v
py -3.11 -m unittest discover -s tests -v
```

## License

MIT. See [LICENSE](LICENSE).
