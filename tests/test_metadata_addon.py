import tempfile
import unittest
from pathlib import Path
from unittest import mock

import metadata_addon


class MetadataAddonTests(unittest.TestCase):
    def test_check_reports_missing_exiftool(self):
        with mock.patch("metadata_addon.shutil.which", return_value=None):
            result = metadata_addon.main(["check"])

        self.assertEqual(result, 1)

    def test_purge_refuses_without_yes(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            image = Path(temp_dir) / "sample.jpg"
            image.write_bytes(b"fake")

            with mock.patch("metadata_addon.shutil.which", return_value="/usr/bin/exiftool"):
                result = metadata_addon.main(["purge", temp_dir])

        self.assertEqual(result, 2)

    def test_purge_dry_run_builds_preserve_command(self):
        captured = []

        def fake_run(args, dry_run=False):
            captured.append((args, dry_run))
            return mock.Mock(returncode=0)

        with tempfile.TemporaryDirectory() as temp_dir:
            image = Path(temp_dir) / "sample.jpg"
            image.write_bytes(b"fake")

            with mock.patch("metadata_addon.shutil.which", return_value="/usr/bin/exiftool"):
                with mock.patch("metadata_addon.run_command", side_effect=fake_run):
                    result = metadata_addon.main(["purge", "--dry-run", temp_dir])

        self.assertEqual(result, 0)
        command, dry_run = captured[0]
        self.assertTrue(dry_run)
        self.assertIn("-all=", command)
        self.assertIn("-ICC_Profile", command)
        self.assertIn("-EXIF:Orientation", command)
        self.assertIn("-GPS:All=", command)

    def test_focused_dump_uses_focused_tags(self):
        captured = []

        def fake_run(args, dry_run=False):
            captured.append(args)
            return mock.Mock(returncode=0)

        with tempfile.TemporaryDirectory() as temp_dir:
            image = Path(temp_dir) / "sample.jpg"
            image.write_bytes(b"fake")

            with mock.patch("metadata_addon.shutil.which", return_value="/usr/bin/exiftool"):
                with mock.patch("metadata_addon.run_command", side_effect=fake_run):
                    result = metadata_addon.main(["focused-dump", temp_dir])

        self.assertEqual(result, 0)
        command = captured[0]
        self.assertIn("-DateTimeOriginal", command)
        self.assertIn("-GPS:All", command)
        self.assertIn("-MakerNotes:All", command)


if __name__ == "__main__":
    unittest.main()
