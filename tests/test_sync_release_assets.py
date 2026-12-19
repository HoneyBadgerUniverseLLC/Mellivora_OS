"""Offline tests of the non-destructive release upload contract."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import sync_release_assets as sync


class ReleaseAssetsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.paths = [Path(folder.name) / name for name in ("disc.iso", "SHA256SUMS")]
        for path in self.paths:
            path.write_bytes(path.name.encode())
        self.assets = [
            dict(name=path.name, digest=sync.digest(path), state="uploaded")
            for path in self.paths
        ]

    def check(self, before, after, missing):
        with patch.object(sync, "release_assets", side_effect=[before, after]), \
             patch.object(sync, "upload") as upload:
            sync.sync("owner/repo", "v16.1.0", self.paths)
            if missing:
                upload.assert_called_once_with("owner/repo", "v16.1.0", missing)
            else:
                upload.assert_not_called()

    def test_fresh_release(self):
        self.check([], self.assets, self.paths)

    def test_exact_rerun(self):
        self.check(self.assets, self.assets, [])

    def test_partial_upload_resumes(self):
        self.check(self.assets[:1], self.assets, self.paths[1:])

    def test_existing_conflict_never_uploads(self):
        for bad in (dict(digest="sha256:other"), dict(digest=None), dict(state="starter")):
            with self.subTest(bad=bad):
                asset = dict(self.assets[0], **bad)
                with patch.object(sync, "release_assets", return_value=[asset]), \
                     patch.object(sync, "upload") as upload:
                    with self.assertRaisesRegex(ValueError, "refusing replacement"):
                        sync.sync("owner/repo", "v16.1.0", self.paths)
                    upload.assert_not_called()

    def test_post_upload_verification_failure(self):
        with patch.object(sync, "release_assets", side_effect=[[], self.assets[:1]]), \
             patch.object(sync, "upload"):
            with self.assertRaisesRegex(ValueError, "Missing uploaded asset"):
                sync.sync("owner/repo", "v16.1.0", self.paths)

    def test_duplicate_local_name_refused(self):
        with patch.object(sync, "release_assets") as fetch:
            with self.assertRaisesRegex(ValueError, "Duplicate local"):
                sync.sync("owner/repo", "v16.1.0", self.paths * 2)
            fetch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
