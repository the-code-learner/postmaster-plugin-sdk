"""Adversarial ZIP package inspection tests. No extracted or executed files."""
from __future__ import annotations

import io
from pathlib import Path
import stat
import tempfile
import unittest
import zipfile

from postmaster_plugin_sdk.archive import (
    ArchiveInspectionError, inspect_plugin_zip,
)


class ZipInspectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.archive = Path(self.temp.name) / "candidate.zip"

    def write(self, records, *, compression=zipfile.ZIP_STORED):
        with zipfile.ZipFile(self.archive, "w", compression=compression) as result:
            for name, value in records:
                result.writestr(name, value)

    def test_valid_metadata_only_package(self):
        self.write([
            ("plugin.yaml", "id: com.example.hello\nplugin_api: 1\n"),
            ("src/hello.py", "def greet(): return 'hello'\n"),
            ("README.md", "Example plugin\n"),
        ])
        result = inspect_plugin_zip(self.archive)
        self.assertTrue(result.manifest_present)
        self.assertEqual(result.file_count, 3)
        self.assertEqual(len(result.sha256), 64)

    def test_rejects_missing_root_manifest(self):
        self.write([("nested/plugin.yaml", "x")])
        with self.assertRaises(ArchiveInspectionError):
            inspect_plugin_zip(self.archive)

    def test_rejects_manifest_directory_spoofing(self):
        self.write([("plugin.yaml/", ""), ("src/code.py", "pass")])
        with self.assertRaises(ArchiveInspectionError):
            inspect_plugin_zip(self.archive)

    def test_rejects_parent_escape(self):
        self.write([("plugin.yaml", "x"), ("../outside.txt", "secret")])
        with self.assertRaises(ArchiveInspectionError):
            inspect_plugin_zip(self.archive)

    def test_rejects_absolute_windows_and_backslash_paths(self):
        for dangerous in ("/etc/passwd", "C:/Windows/system.ini",
                          "folder\\escape", "folder/../escape",
                          "folder//escape", "folder/./escape"):
            with self.subTest(dangerous=dangerous):
                self.write([("plugin.yaml", "x"), (dangerous, "data")])
                with self.assertRaises(ArchiveInspectionError):
                    inspect_plugin_zip(self.archive)

    def test_rejects_symlink_entry(self):
        symbolic = zipfile.ZipInfo("src/symlink")
        symbolic.create_system = 3
        symbolic.external_attr = (stat.S_IFLNK | 0o777) << 16
        self.write([("plugin.yaml", "x"), ("src/symlink", "destination")])
        with zipfile.ZipFile(self.archive, "a") as result:
            # Create an actual Unix-typed symlink under a distinct filename.
            symbolic.filename = "src/symlink2"
            result.writestr(symbolic, "sensitive")
        with self.assertRaises(ArchiveInspectionError):
            inspect_plugin_zip(self.archive)

    def test_rejects_duplicate_and_case_collision(self):
        self.write([("plugin.yaml", "x"), ("src/Hello.py", "a"),
                    ("src/hello.py", "b")])
        with self.assertRaises(ArchiveInspectionError):
            inspect_plugin_zip(self.archive)

    def test_rejects_excessive_compression_ratio(self):
        self.write([("plugin.yaml", "x"), ("payload.txt", "A"*200_000)],
                   compression=zipfile.ZIP_DEFLATED)
        with self.assertRaises(ArchiveInspectionError):
            inspect_plugin_zip(self.archive)

    def test_rejects_too_many_files(self):
        rows = [("plugin.yaml", "x")]
        rows.extend((f"lib/{i:04d}.py", "pass") for i in range(256))
        self.write(rows)
        with self.assertRaises(ArchiveInspectionError):
            inspect_plugin_zip(self.archive)

    def test_rejects_corrupted_archive(self):
        self.archive.write_bytes(b"not-a-zip")
        with self.assertRaises(ArchiveInspectionError):
            inspect_plugin_zip(self.archive)

    def test_archive_sha_is_stable_and_not_approval(self):
        self.write([("plugin.yaml", "x")])
        first = inspect_plugin_zip(self.archive)
        second = inspect_plugin_zip(self.archive)
        self.assertEqual(first.sha256, second.sha256)
        self.assertEqual(first.file_count, 1)


if __name__ == "__main__":
    unittest.main()
