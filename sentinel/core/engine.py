"""High-level orchestration for SENTINEL."""

from __future__ import annotations

from pathlib import Path

from sentinel.core.models import ScanResult
from sentinel.scanners.files import scan_directory


class SentinelEngine:
    """Coordinate inspection tasks without changing the inspected system."""

    def scan(
        self,
        root: str | Path,
        *,
        max_files: int | None = None,
        max_file_size_mb: int = 100,
        include: tuple[str, ...] = (),
        exclude: tuple[str, ...] = (),
    ) -> ScanResult:
        """Inspect a directory and return a normalized result."""
        if max_file_size_mb < 1:
            raise ValueError("max_file_size_mb must be at least 1")
        return scan_directory(
            root,
            max_files=max_files,
            max_file_size_bytes=max_file_size_mb * 1024 * 1024,
            include=include,
            exclude=exclude,
        )
