"""Formatting helpers used by the command-line interface."""

from __future__ import annotations


def format_bytes(value: int) -> str:
    """Format a non-negative byte count using binary units."""
    if value < 0:
        raise ValueError("byte count cannot be negative")

    amount = float(value)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if amount < 1024 or unit == "TiB":
            return f"{amount:.1f} {unit}"
        amount /= 1024

    return f"{amount:.1f} TiB"
