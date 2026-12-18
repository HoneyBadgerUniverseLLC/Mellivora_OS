#!/usr/bin/env python3
"""An image builder must never silently replace an existing filesystem format."""
import hashlib
import struct
from unittest.mock import patch
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import populate


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class FormatSelectionTest(unittest.TestCase):
    def make_image(self, directory, version):
        path = Path(directory) / "disk.img"
        with path.open("wb") as stream:
            stream.truncate(16 * 1024 * 1024)
        fs = populate.FSImage(str(path), version=version)
        fs.add_file("keep.txt", b"must survive")
        fs.finalize()
        return path

    def test_new_unspecified_image_is_v4_and_has_valid_superblock_crc(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_image(directory, None)
            with path.open("rb") as stream:
                stream.seek(populate.HBFS_SUPERBLOCK_LBA * populate.SECTOR_SIZE)
                sb = bytearray(stream.read(populate.SECTOR_SIZE))
            self.assertEqual(struct.unpack_from("<II", sb), (populate.HBFS4_MAGIC, 4))
            saved = struct.unpack_from("<I", sb, populate.HBFS4_OFF_CHECKSUM)[0]
            self.assertEqual(saved, populate.superblock_checksum(sb))

    def test_explicit_v3_still_creates_v3(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_image(directory, 3)
            with path.open("rb") as stream:
                stream.seek(populate.HBFS_SUPERBLOCK_LBA * populate.SECTOR_SIZE)
                self.assertEqual(struct.unpack("<II", stream.read(8)), (populate.HBFS_MAGIC, 3))

    def test_cache_isolated_by_image_path(self):
        with patch.dict("os.environ", {}, clear=True), tempfile.TemporaryDirectory() as directory:
            first = str(Path(directory) / "one.img")
            second = str(Path(directory) / "two.img")
            first_cache = populate._cache_path(first)
            second_cache = populate._cache_path(second)
            self.assertNotEqual(first_cache, second_cache)
            populate._save_cache(first_cache, {"old.bin": 1}, {"old.bin"})
            self.assertEqual(populate._load_cache(second_cache), ({}, set()))
            self.assertEqual(populate._cache_path("mellivora.img"), ".populate_cache")

    def test_explicit_cross_format_request_refuses_without_writing(self):
        for original, requested in ((3, 4), (4, 3)):
            with self.subTest(original=original), tempfile.TemporaryDirectory() as directory:
                path = self.make_image(directory, original)
                before = digest(path)
                with self.assertRaisesRegex(SystemExit, "format"):
                    populate.FSImage(str(path), version=requested)
                self.assertEqual(digest(path), before)

    def test_unspecified_format_preserves_existing_volume(self):
        for version in (3, 4):
            with self.subTest(version=version), tempfile.TemporaryDirectory() as directory:
                path = self.make_image(directory, version)
                before = digest(path)
                fs = populate.FSImage(str(path))
                try:
                    self.assertEqual(fs.version, version)
                    self.assertTrue(fs.preserve_mode)
                finally:
                    fs.img.close()
                self.assertEqual(digest(path), before)

    def test_unknown_nonzero_superblock_is_not_reformatted(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "unknown.img"
            with path.open("wb") as stream:
                stream.truncate(16 * 1024 * 1024)
                stream.seek(populate.HBFS_SUPERBLOCK_LBA * 512)
                stream.write(b"BAD!")
            before = digest(path)
            with self.assertRaisesRegex(SystemExit, "format"):
                populate.FSImage(str(path), version=4)
            self.assertEqual(digest(path), before)


if __name__ == "__main__":
    unittest.main()
