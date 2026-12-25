"""Attach missing release assets; never replace or silently accept changed bytes."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from urllib.parse import quote


def gh_json(*args):
    return json.loads(subprocess.check_output(["gh", "api", *args], text=True))


def release_assets(repo, tag):
    release = gh_json(f"repos/{repo}/releases/tags/{quote(tag, safe='')}")
    pages = gh_json(f"repos/{repo}/releases/{release['id']}/assets?per_page=100",
                    "--paginate", "--slurp")
    return [asset for page in pages for asset in page]


def local_digest(path):
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"Not a regular asset: {path}")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return "sha256:" + digest.hexdigest()


def missing_assets(paths, remote):
    existing = {}
    for asset in remote:
        name = asset["name"]
        if name in existing:
            raise ValueError(f"Duplicate remote asset name: {name}")
        existing[name] = asset
    seen = set()
    missing = []
    for path in paths:
        if path.name in seen:
            raise ValueError(f"Duplicate local asset name: {path.name}")
        seen.add(path.name)
        digest = local_digest(path)
        old = existing.get(path.name)
        if old is None:
            missing.append(path)
        elif (old.get("state") != "uploaded" or old.get("digest") != digest
              or old.get("size") != path.stat().st_size):
            raise ValueError(f"Existing asset differs or is unverifiable: {path.name}; refusing to replace")
        else:
            print(f"Verified existing asset: {path.name}", flush=True)
    return missing


def attach(repo, tag, paths):
    missing = missing_assets(paths, release_assets(repo, tag))
    if missing:
        # Preflight every file before attempting any upload. No --clobber.
        subprocess.run(["gh", "release", "upload", tag, "--repo", repo,
                        *(str(path.resolve()) for path in missing)], check=True)
    if missing_assets(paths, release_assets(repo, tag)):
        raise ValueError("Release is missing expected assets after upload")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    attach(args.repo, args.tag, args.files)


if __name__ == "__main__":
    main()
