import unittest

from release_notes import notes

CHANGELOG = """# Changelog

## [Unreleased]

### Added

- Something new

## [1.1.0] - 2027-02-28

- The second one

## [1.0.0]

- The first one, without a date
"""


class ReleaseNotesTest(unittest.TestCase):
    def test_takes_only_the_text_of_the_version(self):
        self.assertEqual(notes("v1.1.0", CHANGELOG), "- The second one")

    def test_a_candidate_takes_the_text_of_its_version(self):
        self.assertTrue(notes("v1.1.0-rc.2", CHANGELOG).endswith("\n\n- The second one"))

    def test_a_candidate_takes_what_is_not_released_yet(self):
        text = notes("v1.2.0-rc.1", CHANGELOG)
        self.assertIn("release candidate of 1.2.0", text)
        self.assertTrue(text.endswith("- Something new"))

    def test_refuses_what_is_no_version(self):
        for tag in ("1.0.0", "v1.0", "v01.0.0", "v1.0.0-rc", "v1.0.0-rc.0", "v1.0.0-beta.1", "v1.1.0\n", "v1.1.0;ls"):
            with self.subTest(tag), self.assertRaisesRegex(SystemExit, "is no version"):
                notes(tag, CHANGELOG)

    def test_refuses_a_version_without_a_date_or_an_entry(self):
        for tag in ("v1.0.0", "v1.2.0"):
            with self.subTest(tag), self.assertRaisesRegex(SystemExit, "needs a heading with a date"):
                notes(tag, CHANGELOG)

    def test_refuses_an_empty_entry(self):
        with self.assertRaisesRegex(SystemExit, "says nothing"):
            notes("v2.0.0", "## [2.0.0] - 2027-01-01\n\n## [1.0.0] - 2026-01-01\n\n- Old\n")


if __name__ == "__main__":
    unittest.main()
