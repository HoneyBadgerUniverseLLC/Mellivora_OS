"""Regression checks for retry-safe release asset attachment."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import release_assets as release


class ReleaseAssetsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.a = Path(self.temp.name) / "a.iso"
        self.b = Path(self.temp.name) / "b.iso"
        self.a.write_bytes(b"first")
        self.b.write_bytes(b"second")

    def asset(self, path):
        return {"name": path.name, "digest": release.local_digest(path),
                "size": path.stat().st_size, "state": "uploaded"}

    def test_identical_assets_are_not_uploaded(self):
        with patch.object(release, "release_assets", return_value=[self.asset(self.a)]), \
             patch.object(release.subprocess, "run") as run:
            release.attach("owner/repo", "v1", [self.a])
            run.assert_not_called()

    def test_only_missing_asset_is_uploaded(self):
        with patch.object(release, "release_assets", side_effect=[
            [self.asset(self.a)], [self.asset(self.a), self.asset(self.b)]
        ]), patch.object(release.subprocess, "run") as run:
            release.attach("owner/repo", "v1", [self.a, self.b])
            run.assert_called_once_with(["gh", "release", "upload", "v1", "--repo",
                                         "owner/repo", str(self.b.resolve())], check=True)

    def test_mismatch_prevents_any_upload(self):
        for changes in ({"digest": "sha256:wrong"}, {"digest": None},
                        {"state": "starter"}, {"size": 0}):
            with self.subTest(changes=changes), \
                 patch.object(release, "release_assets", return_value=[self.asset(self.a) | changes]), \
                 patch.object(release.subprocess, "run") as run:
                with self.assertRaisesRegex(ValueError, "refusing to replace"):
                    release.attach("owner/repo", "v1", [self.b, self.a])
                run.assert_not_called()

    def test_missing_local_file_prevents_upload(self):
        self.b.unlink()
        with patch.object(release, "release_assets", return_value=[]), \
             patch.object(release.subprocess, "run") as run:
            with self.assertRaises(ValueError):
                release.attach("owner/repo", "v1", [self.a, self.b])
            run.assert_not_called()

    def test_post_upload_verification(self):
        with patch.object(release, "release_assets", side_effect=[[], []]), \
             patch.object(release.subprocess, "run"):
            with self.assertRaisesRegex(ValueError, "missing expected assets"):
                release.attach("owner/repo", "v1", [self.a])


if __name__ == "__main__":
    unittest.main()
