"""Metadata-only and bounded-content inspection of a prospective plugin ZIP.

No archive entries are extracted to disk or imported/executed. This is a
**preflight**, not publisher authentication, signature verification, malware
detection, a production ZIP installer or a replacement for process isolation.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path
import re
import stat
import zipfile


MAX_ARCHIVE_BYTES = 32 * 1024 * 1024
MAX_FILES = 256
MAX_ENTRY_UNCOMPRESSED_BYTES = 8 * 1024 * 1024
MAX_TOTAL_UNCOMPRESSED_BYTES = 64 * 1024 * 1024
MAX_EXPANSION_RATIO = 100
READ_BLOCK = 128 * 1024
_WINDOWS_DRIVE = re.compile(r"^[A-Za-z]:")


class ArchiveInspectionError(ValueError):
    """Unsafe or malformed plugin package; messages contain no file contents."""


@dataclass(frozen=True)
class ArchiveInspection:
    sha256: str
    file_count: int
    uncompressed_bytes: int
    compressed_bytes: int
    manifest_present: bool


def _validated_filename(raw: str) -> str:
    if not isinstance(raw, str) or not raw or len(raw) > 400:
        raise ArchiveInspectionError("archive entry has invalid name")
    if "\\" in raw or "\x00" in raw or raw.startswith("/") or _WINDOWS_DRIVE.match(raw):
        raise ArchiveInspectionError("archive entry uses unsafe path")
    directory = raw.endswith("/")
    canonical = raw[:-1] if directory else raw
    segments = canonical.split("/")
    if not canonical or any(
        not segment or segment in (".", "..") or segment.endswith(".")
        or segment.endswith(" ") or ":" in segment
        for segment in segments
    ):
        raise ArchiveInspectionError("archive entry has unsafe path segment")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in canonical):
        raise ArchiveInspectionError("archive entry has control characters")
    if canonical.startswith("__MACOSX/"):
        raise ArchiveInspectionError("archive contains platform-specific metadata")
    # Disallow case variants because they can collide on case-insensitive
    # filesystems and confuse manifest references.
    return canonical.casefold()


def inspect_plugin_zip(path: str | Path) -> ArchiveInspection:
    """Inspect ZIP bytes with strict budget, path and file-type validation.

    Reads each entry's data through ZipFile.open to check CRC/integrity and
    true uncompressed volume, without extracting into the host filesystem.
    """
    path = Path(path)
    try:
        archive_size = path.stat().st_size
    except OSError as exc:
        raise ArchiveInspectionError("cannot read plugin ZIP") from exc
    if not 0 < archive_size <= MAX_ARCHIVE_BYTES:
        raise ArchiveInspectionError("archive exceeds compressed-size limit")
    digest = hashlib.sha256()
    try:
        with path.open("rb") as source:
            while chunk := source.read(READ_BLOCK):
                digest.update(chunk)
    except OSError as exc:
        raise ArchiveInspectionError("cannot hash plugin ZIP") from exc
    seen: set[str] = set()
    manifest_file_present = False
    file_count = 0
    uncompressed = 0
    compressed = 0
    try:
        with zipfile.ZipFile(path, "r") as archive:
            members = archive.infolist()
            if not members or len(members) > MAX_FILES + 128:
                raise ArchiveInspectionError("invalid archive entry count")
            for entry in members:
                key = _validated_filename(entry.filename)
                if key in seen:
                    raise ArchiveInspectionError("duplicate or case-colliding archive path")
                seen.add(key)
                if entry.flag_bits & 0x1:
                    raise ArchiveInspectionError("encrypted archive entry unsupported")
                if entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                    raise ArchiveInspectionError("unsupported archive compression")
                mode = (entry.external_attr >> 16) & 0xFFFF
                kind = stat.S_IFMT(mode)
                if kind not in (0, stat.S_IFREG, stat.S_IFDIR):
                    raise ArchiveInspectionError("special file or symlink forbidden")
                if entry.is_dir():
                    if kind == stat.S_IFREG:
                        raise ArchiveInspectionError("directory with regular-file type")
                    continue
                if kind == stat.S_IFDIR:
                    raise ArchiveInspectionError("file with directory type")
                if key == "plugin.yaml":
                    manifest_file_present = True
                file_count += 1
                if file_count > MAX_FILES:
                    raise ArchiveInspectionError("too many plugin files")
                if entry.file_size > MAX_ENTRY_UNCOMPRESSED_BYTES:
                    raise ArchiveInspectionError("plugin file too large")
                if entry.file_size > MAX_EXPANSION_RATIO * max(1, entry.compress_size):
                    raise ArchiveInspectionError("excessive archive compression ratio")
                if uncompressed + entry.file_size > MAX_TOTAL_UNCOMPRESSED_BYTES:
                    raise ArchiveInspectionError("archive expands beyond size budget")
                count = 0
                with archive.open(entry) as stream:
                    while block := stream.read(READ_BLOCK):
                        count += len(block)
                        if count > MAX_ENTRY_UNCOMPRESSED_BYTES:
                            raise ArchiveInspectionError("uncompressed entry exceeds limit")
                if count != entry.file_size:
                    raise ArchiveInspectionError("archive entry size mismatch")
                uncompressed += count
                compressed += entry.compress_size
    except (OSError, EOFError, zipfile.BadZipFile, RuntimeError) as exc:
        raise ArchiveInspectionError("invalid or corrupted plugin ZIP") from exc

    if not manifest_file_present:
        raise ArchiveInspectionError("missing root plugin.yaml")
    if file_count == 0:
        raise ArchiveInspectionError("plugin ZIP has no files")
    return ArchiveInspection(
        sha256=digest.hexdigest(), file_count=file_count,
        uncompressed_bytes=uncompressed, compressed_bytes=compressed,
        manifest_present=True,
    )


__all__ = ["ArchiveInspection", "ArchiveInspectionError", "inspect_plugin_zip"]
