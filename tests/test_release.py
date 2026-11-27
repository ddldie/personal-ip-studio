import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from check_release import audit_text, release_files, validate
from package_release import package


class ReleaseTests(unittest.TestCase):
    def test_real_release_passes(self):
        self.assertEqual(validate(), [])

    def test_sensitive_values_are_reported_without_echoing(self):
        cases = [
            "Z:" + chr(92) + "Users" + chr(92) + "example" + chr(92) + "file.txt",
            "example" + "@" + "sample.org",
            "ghp_" + "a" * 32,
            "-----BEGIN " + "PRIVATE KEY-----",
            "https://" + "demo:password" + "@" + "example.invalid",
            "api_key = " + '"' + "a" * 24 + '"',
        ]
        for value in cases:
            with self.subTest(kind=cases.index(value)):
                result = audit_text(value)
                self.assertTrue(result)
                self.assertNotIn(value, "\n".join(result))

    def test_traversal_and_binary_files_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for entry in ("../outside.txt", "/absolute.txt", "image.png", ".git/config"):
                with self.subTest(entry=entry):
                    (root / "release-files.json").write_text(json.dumps([entry]), encoding="utf-8")
                    (root / "image.png").write_bytes(b"image data")
                    with self.assertRaises(ValueError):
                        release_files(root)

    def test_archive_matches_allowlist_and_contains_no_metadata_or_output(self):
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "release.zip"
            digest = package(destination)
            self.assertEqual(len(digest), 64)
            expected = {"personal-ip-studio/" + p.relative_to(ROOT).as_posix() for p in release_files()}
            with zipfile.ZipFile(destination) as archive:
                self.assertEqual(set(archive.namelist()), expected)
                self.assertIsNone(archive.testzip())
                for info in archive.infolist():
                    self.assertEqual(info.extra, b"")
                    self.assertEqual(info.comment, b"")
                    self.assertEqual(audit_text(archive.read(info).decode("utf-8")), [])
            with self.assertRaises(FileExistsError):
                package(destination)


if __name__ == "__main__":
    unittest.main()
