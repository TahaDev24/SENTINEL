"""Read-only system resource snapshot."""

from __future__ import annotations

import platform
import socket
from pathlib import Path

import psutil

from sentinel.core.models import SystemSnapshot, utc_now


def get_system_snapshot() -> SystemSnapshot:
    """Collect basic resource metrics for the current machine."""
    cpu_percent = psutil.cpu_percent(interval=0.25)
    memory = psutil.virtual_memory()
    disk_path = Path.cwd().anchor or "/"
    disk = psutil.disk_usage(disk_path)

    return SystemSnapshot(
        platform=f"{platform.system()} {platform.release()}",
        hostname=socket.gethostname(),
        cpu_percent=round(cpu_percent, 1),
        memory_total_bytes=memory.total,
        memory_used_bytes=memory.used,
        memory_percent=round(memory.percent, 1),
        disk_total_bytes=disk.total,
        disk_used_bytes=disk.used,
        disk_percent=round(disk.percent, 1),
        disk_path=disk_path,
        captured_at=utc_now(),
    )
