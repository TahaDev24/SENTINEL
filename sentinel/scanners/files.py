"""Read-only file inventory and descriptive review flags."""

from __future__ import annotations

import fnmatch
import hashlib
import os
import stat
from datetime import datetime, timezone
from pathlib import Path

from sentinel.core.models import Finding, ScanResult, utc_now

_REVIEW_EXTENSIONS = {
    ".bat",
    ".cmd",
    ".com",
    ".dll",
    ".exe",
    ".jar",
    ".js",
    ".msi",
    ".ps1",
    ".scr",
    ".sh",
    ".vbs",
}


def _hash_open_file(path: Path) -> tuple[str, os.stat_result]:
    """Hash a regular file through a file descriptor, without executing it."""
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags)
    with os.fdopen(descriptor, "rb") as stream:
        file_stat = os.fstat(stream.fileno())
        if not stat.S_ISREG(file_stat.st_mode):
            raise OSError("file is no longer a regular file")
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest(), file_stat


def scan_directory(
    root: str | Path,
    *,
    max_files: int | None = None,
    max_file_size_bytes: int = 100 * 1024 * 1024,
    include: tuple[str, ...] = (),
    exclude: tuple[str, ...] = (),
) -> ScanResult:
    """Inventory regular files beneath root without following directory symlinks.

    Extension, hidden-name, and size flags are review hints only. They do not
    indicate that a file is malicious.
    """
    base = Path(root).expanduser().resolve(strict=True)
    if not base.is_dir():
        raise NotADirectoryError(f"Not a directory: {base}")
    if max_files is not None and max_files < 1:
        raise ValueError("max_files must be at least 1")
    if max_file_size_bytes < 1:
        raise ValueError("max_file_size_bytes must be at least 1")

    started = utc_now()
    findings: list[Finding] = []
    errors: list[str] = []
    total_bytes = 0

    def record_walk_error(error: OSError) -> None:
        location = error.filename or str(base)
        errors.append(f"{location}: {error.strerror or error}")

    for current, directories, filenames in os.walk(
        base,
        topdown=True,
        followlinks=False,
        onerror=record_walk_error,
    ):
        current_path = Path(current)
        directories[:] = sorted(
            name for name in directories if not (current_path / name).is_symlink()
        )

        for filename in sorted(filenames):
            path = current_path / filename
            relative_path = path.relative_to(base).as_posix()
            if include and not any(
                fnmatch.fnmatchcase(relative_path, pattern) for pattern in include
            ):
                continue
            if any(fnmatch.fnmatchcase(relative_path, pattern) for pattern in exclude):
                continue
            try:
                if path.is_symlink():
                    continue

                digest, metadata = _hash_open_file(path)
                flags: list[str] = []

                if path.suffix.lower() in _REVIEW_EXTENSIONS:
                    flags.append("executable_or_script_extension")
                if metadata.st_size > max_file_size_bytes:
                    flags.append("large_file")
                if path.name.startswith("."):
                    flags.append("hidden_name")

                modified = datetime.fromtimestamp(
                    metadata.st_mtime,
                    tz=timezone.utc,
                ).isoformat(timespec="seconds")

                findings.append(
                    Finding(
                        path=relative_path,
                        size_bytes=metadata.st_size,
                        sha256=digest,
                        flags=flags,
                        modified_at=modified,
                    )
                )
                total_bytes += metadata.st_size

                if max_files is not None and len(findings) >= max_files:
                    return ScanResult(
                        root=str(base),
                        started_at=started,
                        finished_at=utc_now(),
                        files_scanned=len(findings),
                        total_bytes=total_bytes,
                        findings=findings,
                        errors=errors,
                    )
            except OSError as exc:
                errors.append(f"{path}: {exc}")

    return ScanResult(
        root=str(base),
        started_at=started,
        finished_at=utc_now(),
        files_scanned=len(findings),
        total_bytes=total_bytes,
        findings=findings,
        errors=errors,
    )
