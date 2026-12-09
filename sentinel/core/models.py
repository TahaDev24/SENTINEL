"""Shared, serialization-friendly data models."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


def utc_now() -> str:
    """Return an ISO-8601 UTC timestamp."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass(slots=True)
class Finding:
    """A review note about a file; it is not a malware verdict."""

    path: str
    size_bytes: int
    sha256: str
    flags: list[str] = field(default_factory=list)
    modified_at: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert the finding to a JSON-compatible dictionary."""
        return asdict(self)


@dataclass(slots=True)
class ScanResult:
    """Result of a read-only directory inspection."""

    root: str
    started_at: str
    finished_at: str
    files_scanned: int
    total_bytes: int
    findings: list[Finding] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Convert the complete scan result to a JSON-compatible dictionary."""
        return {
            "root": self.root,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "files_scanned": self.files_scanned,
            "total_bytes": self.total_bytes,
            "findings": [item.to_dict() for item in self.findings],
            "errors": list(self.errors),
        }


@dataclass(slots=True)
class SystemSnapshot:
    """Point-in-time system resource snapshot."""

    platform: str
    hostname: str
    cpu_percent: float
    memory_total_bytes: int
    memory_used_bytes: int
    memory_percent: float
    disk_total_bytes: int
    disk_used_bytes: int
    disk_percent: float
    disk_path: str
    captured_at: str

    def to_dict(self) -> dict[str, Any]:
        """Convert the snapshot to a JSON-compatible dictionary."""
        return asdict(self)
