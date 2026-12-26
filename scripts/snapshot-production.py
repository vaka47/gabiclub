"""Run locally on the host. Keep the output off the public web root."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import tarfile
import tempfile


def digest(stream):
    h = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        h.update(chunk)
    return h.hexdigest()


def snapshot(root, db, media, destination):
    root, db, media, destination = [
        p.resolve(strict=True) for p in (root, db, media, destination)
    ]
    if (not db.is_file() or not media.is_dir() or not destination.is_dir()
            or not (root / "backend/manage.py").is_file()
            or not (root / "frontend/package.json").is_file()):
        raise ValueError("Check production source paths")
    if any(d == destination or d in destination.parents for d in (root, media)):
        raise ValueError("Backup directory must be outside the website")
    out = Path(tempfile.mkdtemp(prefix="gabiclub-", dir=destination))
    print("Snapshot directory:", out, flush=True)
    files = {}

    def add_tree(base, name):
        for parent, directories, filenames in os.walk(base, onerror=fail):
            parent = Path(parent)
            if name == "code":
                directories[:] = [d for d in directories if d not in
                                  (".git", "node_modules", ".next", "venv", "__pycache__", ".venv")
                                  and (parent / d).resolve() != media]
            for item in directories + filenames:
                path = parent / item
                if path.is_symlink():
                    if path.resolve(strict=True) == media and name == "code":
                        continue
                    raise ValueError(f"Check symbolic link before backup: {path}")
            for item in filenames:
                path = parent / item
                if path == db or str(path).startswith(str(db) + "-"):
                    continue
                if not path.is_file():
                    raise ValueError(f"Not a regular file: {path}")
                files[str(Path(name) / path.relative_to(base))] = path

    def fail(error):
        raise error

    add_tree(root, "code")
    add_tree(media, "media")
    required = db.stat().st_size + sum(p.stat().st_size for p in files.values())
    if shutil.disk_usage(out).free < required * 1.2 + 1024**3:
        raise ValueError("Insufficient space for snapshot")
    copy = out / "db.sqlite3"
    source = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)
    try:
        version = source.execute("PRAGMA data_version").fetchone()
        with sqlite3.connect(copy) as target:
            source.backup(target)
            if target.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise ValueError("Invalid SQLite snapshot")
            if target.execute("PRAGMA foreign_key_check").fetchone():
                raise ValueError("Invalid references")
        target.close()
        archive = out / "site.tar"
        with tarfile.open(archive, "x") as tar:
            for name, path in sorted(files.items()):
                tar.add(path, arcname=name, recursive=False)
        verified = set()
        with tarfile.open(archive, "r:") as tar:
            for item in tar:
                with files[item.name].open("rb") as f, tar.extractfile(item) as saved:
                    if digest(f) != digest(saved):
                        raise ValueError(f"Changed file: {item.name}")
                verified.add(item.name)
        files.clear()
        add_tree(root, "code")
        add_tree(media, "media")
        if verified != files.keys() or version != source.execute("PRAGMA data_version").fetchone():
            raise ValueError("Live data changed, retry in a quiet window")
    finally:
        source.close()
    manifest = {"database": str(db), "media": str(media), "root": str(root), "files": len(files)}
    for path in (copy, archive):
        with path.open("rb") as stream:
            manifest[path.name] = digest(stream)
    (out / "verified.json").write_text(json.dumps(manifest, indent=2))
    print("Verified", len(files), "files and database")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("root", "db", "media", "destination"):
        parser.add_argument("--" + key, required=True, type=Path)
    snapshot(**vars(parser.parse_args()))
