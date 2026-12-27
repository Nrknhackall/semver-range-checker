import unittest

from semver_range_checker import SemVerError, Version, matches


class SemVerTests(unittest.TestCase):
    def test_numeric_order(self):
        self.assertLess(Version.parse("1.9.0"), Version.parse("1.10.0"))

    def test_prerelease_precedes_release(self):
        self.assertLess(Version.parse("1.0.0-rc.1"), Version.parse("1.0.0"))

    def test_prerelease_identifiers(self):
        self.assertLess(Version.parse("1.0.0-alpha.9"), Version.parse("1.0.0-alpha.10"))

    def test_build_metadata_does_not_change_precedence(self):
        self.assertEqual(Version.parse("1.2.3+abc"), Version.parse("1.2.3+xyz"))

    def test_equal_precedence_versions_have_equal_hashes(self):
        first = Version.parse("1.2.3+abc")
        second = Version.parse("1.2.3+xyz")
        self.assertEqual(first, second)
        self.assertEqual(hash(first), hash(second))
        self.assertEqual(len({first, second}), 1)

    def test_large_core_numbers_parse_and_compare(self):
        lower = Version.parse("1" * 5000 + ".0.0")
        higher = Version.parse("9" * 5000 + ".0.0")
        self.assertLess(lower, higher)

    def test_large_numeric_prerelease_identifiers_compare_without_integer_conversion(self):
        lower = Version.parse("1.0.0-" + "9" * 5000)
        higher = Version.parse("1.0.0-1" + "0" * 5000)
        self.assertLess(lower, higher)

    def test_greater_equal_and_less(self):
        self.assertTrue(matches("1.5.0", ">=1.2.0 <2.0.0"))

    def test_exclusive_upper_boundary(self):
        self.assertFalse(matches("2.0.0", ">=1.2.0 <2.0.0"))

    def test_inclusive_boundaries(self):
        self.assertTrue(matches("1.2.0", ">=1.2.0 <=1.2.0"))

    def test_default_exact_comparator(self):
        self.assertTrue(matches("1.2.3", "1.2.3"))

    def test_unmentioned_prerelease_excluded(self):
        self.assertFalse(matches("1.2.3-beta", ">=1.0.0 <2.0.0"))

    def test_matching_prerelease_enabled(self):
        self.assertTrue(matches("1.2.3-beta", ">=1.2.3-alpha <2.0.0"))

    def test_rejects_leading_zero_core(self):
        with self.assertRaises(SemVerError):
            Version.parse("01.2.3")

    def test_rejects_non_ascii_core_digits(self):
        for value in ("1٢.0.0", "1.1٢.0", "1.0.1٢"):
            with self.subTest(value=value), self.assertRaises(SemVerError):
                Version.parse(value)

    def test_rejects_numeric_prerelease_leading_zero(self):
        with self.assertRaises(SemVerError):
            Version.parse("1.2.3-01")

    def test_rejects_incomplete_version(self):
        with self.assertRaises(SemVerError):
            Version.parse("1.2")

    def test_rejects_empty_range(self):
        with self.assertRaises(SemVerError):
            matches("1.0.0", " ")


if __name__ == "__main__":
    unittest.main()
