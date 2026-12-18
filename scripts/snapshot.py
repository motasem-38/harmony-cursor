"""Bind a passing test report to the exact source and generated assets tested."""
import hashlib
import os
from pathlib import Path
from render import ROOT


def digest(path):
    data = ("symlink:" + os.readlink(path)).encode() if path.is_symlink() else path.read_bytes()
    return hashlib.sha256(data).hexdigest()


def fingerprint():
    files = [ROOT / "manifest.json", ROOT / "scripts/build.py", ROOT / "scripts/render.py"]
    for name in ("source", "scripts", "tests", "build/png", "dist/windows/Harmony-Cursor-Windows", "dist/linux/Harmony-Cursor-Dark", "dist/macos/Harmony-Cursor-macOS"):
        files.extend(p for p in (ROOT / name).rglob("*")
                     if (p.is_file() or p.is_symlink()) and "docs" not in p.relative_to(ROOT).parts and "__pycache__" not in p.parts)
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(set(files))}


def verify(values):
    if not values:
        raise ValueError("Missing validation fingerprints; rerun scripts/validate.py")
    for relative, expected in values.items():
        if Path(relative).is_absolute() or ".." in Path(relative).parts or "\\" in relative or ":" in relative:
            raise ValueError(f"Unsafe validation path: {relative}")
        if digest(ROOT / relative) != expected:
            raise ValueError(f"Asset changed after validation: {relative}; rebuild and revalidate")
    if set(values) != set(fingerprint()):
        raise ValueError("Artifact set changed after validation; rebuild and revalidate")
