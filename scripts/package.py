"""Deterministic archives: fixed timestamps, safe relative members, SHA-256."""
import gzip
import hashlib
import io
import json
import shutil
import tarfile
import zipfile
from pathlib import Path

from render import ROOT
from snapshot import verify

EPOCH = 1795219200
ZIP_DATE = (2026, 11, 21, 0, 0, 0)


def write_zip(path, files):
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for file, name in sorted(files, key=lambda item: item[1]):
            if Path(name).is_absolute() or ".." in Path(name).parts or "\\" in name or ":" in name:
                raise ValueError(f"Unsafe ZIP member: {name}")
            if file.is_symlink():
                raise ValueError(f"Unexpected ZIP symlink: {file}")
            info = zipfile.ZipInfo(name, ZIP_DATE)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, file.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def tree_files(folder):
    return [(p, p.relative_to(folder.parent).as_posix()) for p in folder.rglob("*") if p.is_file()]


def linux_tar(path, folder):
    with path.open("wb") as raw:
        with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=EPOCH, compresslevel=9) as compressed:
            with tarfile.open(fileobj=compressed, mode="w|") as archive:
                for file in [folder] + sorted(folder.rglob("*")):
                    info = archive.gettarinfo(str(file), arcname=file.relative_to(folder.parent).as_posix())
                    info.uid = info.gid = 0
                    info.uname = info.gname = ""
                    info.mtime = EPOCH
                    info.mode = 0o755 if info.isdir() else (0o777 if info.issym() else 0o644)
                    if info.issym():
                        if "/" in info.linkname or not info.linkname.startswith("harmony-"):
                            raise ValueError(f"Unsafe Linux symlink: {info.name}")
                        archive.addfile(info)
                    elif info.isfile():
                        with file.open("rb") as contents:
                            archive.addfile(info, contents)
                    else:
                        if not info.isdir():
                            raise ValueError(f"Unsupported tar entry: {info.name}")
                        archive.addfile(info)


def validate_archives(folder):
    for path in folder.glob("Harmony-Cursor-*.zip"):
        with zipfile.ZipFile(path) as archive:
            if archive.testzip() is not None:
                raise ValueError(f"Corrupt ZIP: {path}")
            names = archive.namelist()
            if len(names) != len(set(names)) or any(Path(name).is_absolute() or ".." in Path(name).parts or "\\" in name or ":" in name for name in names):
                raise ValueError(f"Unsafe/duplicate ZIP members: {path}")
    with tarfile.open(folder / "Harmony-Cursor-Linux.tar.gz") as archive:
        members = archive.getmembers()
        if not all(m.name.startswith("Harmony-Cursor-Dark/") or m.name == "Harmony-Cursor-Dark" for m in members):
            raise ValueError("Invalid Linux archive root")
        names = {m.name for m in members}
        for member in members:
            if ".." in Path(member.name).parts or Path(member.name).is_absolute() or "\\" in member.name or ":" in member.name:
                raise ValueError(f"Unsafe tar member: {member.name}")
            if not (member.isdir() or member.isfile() or member.issym()):
                raise ValueError(f"Unsupported tar member: {member.name}")
            if member.issym():
                if "/" in member.linkname or str(Path(member.name).parent / member.linkname) not in names:
                    raise ValueError(f"Invalid archived symlink: {member.name}")


def package():
    validation = json.loads((ROOT / "build/validation.json").read_text())
    if validation["success"] is not True:
        raise ValueError("Refusing to package failed tests")
    verify(validation.get("artifact_sha256"))
    output = ROOT / "dist"
    for folder in (ROOT / "dist/windows/Harmony-Cursor-Windows", ROOT / "dist/linux/Harmony-Cursor-Dark", ROOT / "dist/macos/Harmony-Cursor-macOS"):
        shutil.copytree(ROOT / "docs", folder / "docs", dirs_exist_ok=True)
    for platform, foldername in (("Windows", "Harmony-Cursor-Windows"), ("macOS", "Harmony-Cursor-macOS")):
        folder = ROOT / "dist" / ("windows" if platform == "Windows" else "macos") / foldername
        write_zip(output / f"Harmony-Cursor-{platform}.zip", tree_files(folder))
    linux_tar(output / "Harmony-Cursor-Linux.tar.gz", ROOT / "dist/linux/Harmony-Cursor-Dark")
    include = [ROOT / name for name in ("README.md", "LICENSE", "THIRD_PARTY_NOTICES.md", "CHANGELOG.md", "manifest.json", "design-specification.md", "AGENTS.md")]
    for name in ("scripts", "tests", "source", "docs", ".scratch"):
        folder = ROOT / name
        if folder.exists():
            include.extend(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    for name in ("overview", "actual-size", "animated"):
        include.extend(p for p in (ROOT / "previews" / name).rglob("*") if p.is_file())
    include.append(ROOT / "build/validation.json")
    for name in ("smoke-wayland.json", "smoke-x11.json", "reproducibility.json"):
        path = ROOT / "build" / name
        if path.exists():
            include.append(path)
    write_zip(output / "Harmony-Cursor-Source.zip", [(p, "Harmony-Cursor/" + p.relative_to(ROOT).as_posix()) for p in include])
    shutil.copyfile(ROOT / "previews/overview/Harmony-Cursor-Preview.png", output / "Harmony-Cursor-Preview.png")
    shutil.copyfile(ROOT / "docs/qa-report.md", output / "Harmony-Cursor-QA-Report.md")
    validate_archives(output)
    files = sorted(p for p in output.glob("Harmony-Cursor-*") if p.is_file())
    checksums = "".join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in files)
    (output / "SHA256SUMS.txt").write_text(checksums)
    release = {p.name: {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in files}
    (output / "release-manifest.json").write_text(json.dumps(release, indent=2) + "\n")
    print(json.dumps(release, indent=2))


if __name__ == "__main__":
    package()
