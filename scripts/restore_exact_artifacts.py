"""Restore the original research artifacts from the separately delivered ZIP.
Run from a clean clone of this repo. Dry-run default. Never overwrite changed
research files (only the exact initial import copy or a missing initial path).
"""
import argparse
import csv
import hashlib
import subprocess
from pathlib import Path, PurePosixPath
import zipfile

def blob_hash(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("--apply", action="store_true")
    args = p.parse_args()
    root = Path(git("rev-parse", "--show-toplevel")).resolve()
    with (root / "docs/IMPORT_MANIFEST.tsv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if args.apply and git("status", "--porcelain"):
        raise SystemExit("Refusing to write: working tree is not clean")
    writes = []
    with zipfile.ZipFile(args.archive) as z:
        for row in rows:
            name = row["path"]
            rel = PurePosixPath(name)
            if rel.is_absolute() or ".." in rel.parts or rel.parts[0] != "research":
                raise SystemExit(f"Unsafe manifest path: {name}")
            path = root.joinpath(*rel.parts)
            if not path.resolve().is_relative_to(root) or path.is_symlink():
                raise SystemExit(f"Unsafe destination: {path}")
            payload = z.read(name)
            expected = row["original_git_blob_sha1"]
            if blob_hash(payload) != expected:
                raise SystemExit(f"Archive hash mismatch: {name}")
            exists = path.exists()
            current = blob_hash(path.read_bytes()) if exists else ""
            if current == expected:
                continue
            if current != row["initial_import_git_blob_sha1"]:
                raise SystemExit(f"Unexpected modification: {name}. Review manually.")
            writes.append((path, payload, "replace extracted" if exists else "restore missing"))
    print(f"{len(rows)} original files verified; {len(writes)} writes planned.")
    for path, _, action in writes:
        print(action, path.relative_to(root))
    if args.apply:
        for path, payload, _ in writes:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
        for row in rows:
            assert blob_hash((root / row["path"]).read_bytes()) == row["original_git_blob_sha1"]
        print("All original artifacts verified after write. Review and commit.")
    else:
        print("Dry run: no files changed. Add --apply on a clean branch to restore.")

if __name__ == "__main__":
    main()
