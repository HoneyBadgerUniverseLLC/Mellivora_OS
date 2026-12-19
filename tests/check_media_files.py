"""Read the installed HBFS directories without mounting or writing the disk."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import populate as fs


def check_disk(path):
    with Path(path).open("rb") as stream:
        def entries(lba, size):
            stream.seek(lba * 512)
            raw = stream.read(size)
            assert len(raw) == size
            return {fs.FSImage._entry_name(raw, i): struct.unpack_from("<I", raw, i+260)[0]
                    for i in range(0, size - fs.HBFS_DIR_ENTRY_SIZE + 1, fs.HBFS_DIR_ENTRY_SIZE)
                    if fs.FSImage._entry_used(raw, i)}

        root = entries(fs.HBFS_ROOT_DIR_START, fs.HBFS_ROOT_DIR_SIZE)
        assert {"bin", "games", "docs", "lib"} <= root.keys(), root.keys()
        assert not ({"script.bat", "cprog", "perm_test", "hello_test"} & root.keys())
        for folder in ("bin", "games", "docs"):
            names = entries(fs.HBFS_DATA_START + root[folder] * fs.SECTORS_PER_BLOCK,
                            fs.HBFS_SUBDIR_SIZE)
            extra = [n for n in names if fs.development_program(n)]
            assert not extra, (folder, extra)
            if folder == "bin":
                assert {"banner", "neofetch", "uname", "edit"} <= names.keys()
            if folder == "docs":
                assert {"readme.txt", "license.txt", "gpl3.txt", "legacy.txt"} <= names.keys()
        assert not any(fs.development_program(n) for n in root)
        print("PASS installed files", sorted(root), flush=True)


if __name__ == "__main__":
    for image in sys.argv[1:]:
        check_disk(image)
