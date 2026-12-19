"""Attach verified release assets without replacing published bytes."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from urllib.parse import quote


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def release_assets(repo, tag):
    raw = subprocess.check_output(
        ["gh", "api", f"repos/{repo}/releases/tags/{quote(tag, safe='')}"],
        text=True,
    )
    release = json.loads(raw)
    if release["tag_name"] != tag:
        raise ValueError("Release tag does not match requested tag")
    return release["assets"]


def upload(repo, tag, paths):
    subprocess.run(
        ["gh", "release", "upload", tag, "--repo", repo, "--",
         *(str(path) for path in paths)],
        check=True,
    )


def verify(assets, expected, require_all=False):
    remote = {}
    for asset in assets:
        name = asset["name"]
        if name in remote:
            raise ValueError(f"Duplicate remote asset: {name}")
        remote[name] = asset
    missing = []
    for name, checksum in expected.items():
        asset = remote.get(name)
        if asset is None:
            if require_all:
                raise ValueError(f"Missing uploaded asset: {name}")
            missing.append(name)
        elif asset.get("state") != "uploaded" or asset.get("digest") != checksum:
            raise ValueError(
                f"Existing asset {name} is not an exact verified match "
                f"(remote={asset.get('digest')}, local={checksum}, "
                f"state={asset.get('state')}); refusing replacement"
            )
    return missing


def sync(repo, tag, paths):
    by_name = {path.name: path for path in paths}
    if len(by_name) != len(paths):
        raise ValueError("Duplicate local asset basename")
    expected = {name: digest(path) for name, path in by_name.items()}
    missing = verify(release_assets(repo, tag), expected)
    if missing:
        print("Uploading missing assets:", ", ".join(missing), flush=True)
        upload(repo, tag, [by_name[name] for name in missing])
    else:
        print("All release assets already match; nothing to upload.", flush=True)
    verify(release_assets(repo, tag), expected, require_all=True)
    print(f"Verified {len(expected)} release assets.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo")
    parser.add_argument("tag")
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        sync(args.repo, args.tag, args.paths)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Release upload refused or failed: {error}\n")
