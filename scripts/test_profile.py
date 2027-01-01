"""Regression checks for the public portfolio's approved links."""
import unittest

from check_profile import README, validate


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.readme = README.read_bytes()

    def test_valid_profile(self):
        validate(self.readme)

    def test_invalid_profiles(self):
        for name, bad in {
            "empty": b"",
            "not UTF-8": b"\xff",
            "missing newline": self.readme.rstrip(b"\n"),
            "CRLF": self.readme.replace(b"\n", b"\r\n"),
            "trailing space": self.readme.replace(b"Ayan\n", b"Ayan \n", 1),
            "wrong repository": self.readme.replace(b"ayanozturk/tusk", b"someone/tusk"),
            "broken link": self.readme.replace(b"[Tusk](", b"[Tusk("),
            "missing project": b"".join(self.readme.splitlines(keepends=True)[:-1]),
            "duplicate project": self.readme + self.readme.splitlines(keepends=True)[-1],
            "empty intro": b"# Ayan\n\n## Open-source projects" + self.readme.split(
                b"## Open-source projects", 1
            )[1],
            "missing side projects": self.readme.split(b"## Side projects", 1)[0],
            "wrong product": self.readme.replace(b"https://simbahr.com/", b"https://example.com/"),
            "wrong store app": self.readme.replace(b"com.collectionsapp", b"com.other.app"),
            "wrong Last Done tester link": self.readme.replace(
                b"com.ayan.lastdone", b"com.other.app"
            ),
            "unverified Last Done public listing": self.readme.replace(
                b"https://play.google.com/apps/testing/com.ayan.lastdone",
                b"https://play.google.com/store/apps/details?id=com.ayan.lastdone"
            ),
            "private testing link": self.readme.replace(
                b"https://play.google.com/store/apps/details?id=com.collectionsapp&hl=en_GB",
                b"https://play.google.com/apps/testing/com.collectionsapp"
            ),
            "unapproved secondary link": self.readme.replace(
                b"Android and iOS apps in development.",
                b"Mobile app [testing](https://example.com/)."
            ),
            "unapproved bare link": self.readme.replace(
                b"Android and iOS apps in development.", b"https://example.com/"
            ),
        }.items():
            with self.subTest(name=name), self.assertRaises((ValueError, UnicodeError)):
                validate(bad)


if __name__ == "__main__":
    unittest.main()
