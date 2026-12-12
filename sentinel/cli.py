"""Command-line interface for SENTINEL."""

from __future__ import annotations

import argparse
import getpass
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from rich.console import Console
from rich.table import Table

from sentinel import __version__
from sentinel.core.engine import SentinelEngine
from sentinel.monitoring.system import get_system_snapshot
from sentinel.reports.exporters import export_csv, export_html, export_json
from sentinel.scanners.passwords import assess_password
from sentinel.utils.formatting import format_bytes

console = Console()
error_console = Console(stderr=True)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sentinel",
        description="Local-first system monitoring and read-only file inspection.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("system", help="show a system resource snapshot")

    scan = commands.add_parser("scan", help="inspect files under a directory (read-only)")
    scan.add_argument("path", type=Path, help="directory to inspect")
    scan.add_argument("--format", choices=("text", "json", "html", "csv"), default="text")
    scan.add_argument("--output", type=Path, help="write the selected report to this path")
    scan.add_argument("--max-files", type=int, default=None, help="maximum number of files")
    scan.add_argument(
        "--include",
        action="append",
        default=[],
        metavar="GLOB",
        help="only inspect paths matching this glob (repeatable)",
    )
    scan.add_argument(
        "--exclude",
        action="append",
        default=[],
        metavar="GLOB",
        help="skip paths matching this glob (repeatable)",
    )
    scan.add_argument(
        "--max-file-size-mb",
        type=int,
        default=100,
        help="flag files larger than this size in MiB (default: 100)",
    )

    commands.add_parser("password-check", help="check password hygiene locally")
    return parser


def _system_command() -> int:
    snapshot = get_system_snapshot()
    table = Table(title="SENTINEL · System snapshot", border_style="cyan")
    table.add_column("Metric", style="bold")
    table.add_column("Value", justify="right")
    table.add_row("Host", snapshot.hostname)
    table.add_row("Platform", snapshot.platform)
    table.add_row("CPU", f"{snapshot.cpu_percent:.1f}%")
    table.add_row(
        "Memory",
        f"{snapshot.memory_percent:.1f}% "
        f"({format_bytes(snapshot.memory_used_bytes)} / "
        f"{format_bytes(snapshot.memory_total_bytes)})",
    )
    table.add_row(
        f"Disk ({snapshot.disk_path})",
        f"{snapshot.disk_percent:.1f}% "
        f"({format_bytes(snapshot.disk_used_bytes)} / "
        f"{format_bytes(snapshot.disk_total_bytes)})",
    )
    table.add_row("Captured", snapshot.captured_at)
    console.print(table)
    return 0


def _scan_command(args: argparse.Namespace) -> int:
    result = SentinelEngine().scan(
        args.path,
        max_files=args.max_files,
        max_file_size_mb=args.max_file_size_mb,
        include=tuple(args.include),
        exclude=tuple(args.exclude),
    )

    if args.format == "json":
        if args.output:
            output = export_json(result, args.output)
            console.print(f"[green]JSON report saved:[/green] {output}")
        else:
            console.print(
                json.dumps(result.to_dict(), indent=2, ensure_ascii=False),
                markup=False,
            )
    elif args.format == "html":
        if not args.output:
            raise ValueError("--output is required when --format html")
        output = export_html(result, args.output)
        console.print(f"[green]HTML report saved:[/green] {output}")
    elif args.format == "csv":
        if not args.output:
            raise ValueError("--output is required when --format csv")
        output = export_csv(result, args.output)
        console.print(f"[green]CSV report saved:[/green] {output}")
    else:
        table = Table(title="SENTINEL · Directory review", border_style="cyan")
        table.add_column("Relative path")
        table.add_column("Size", justify="right")
        table.add_column("Review flags")
        for finding in result.findings:
            table.add_row(
                finding.path,
                format_bytes(finding.size_bytes),
                ", ".join(finding.flags) or "—",
            )
        console.print(table)
        console.print(
            f"[bold]Files:[/bold] {result.files_scanned}  "
            f"[bold]Total:[/bold] {format_bytes(result.total_bytes)}  "
            f"[bold]Read errors:[/bold] {len(result.errors)}"
        )
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                json.dumps(result.to_dict(), indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            console.print(f"[green]JSON report saved:[/green] {args.output}")

    if result.errors:
        console.print("[yellow]Some files or directories could not be read:[/yellow]")
        for error in result.errors:
            console.print(f"  • {error}")
        return 2

    return 0


def _password_command() -> int:
    assessment = assess_password(
        getpass.getpass("Password (hidden; evaluated locally): ")
    )
    console.print(f"Assessment: [bold]{assessment.label}[/bold] ({assessment.score}/7)")
    for suggestion in assessment.suggestions:
        console.print(f"  • {suggestion}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "system":
            return _system_command()
        if args.command == "scan":
            if args.max_files is not None and args.max_files < 1:
                parser.error("--max-files must be at least 1")
            if args.max_file_size_mb < 1:
                parser.error("--max-file-size-mb must be at least 1")
            return _scan_command(args)
        if args.command == "password-check":
            return _password_command()
    except (OSError, ValueError, EOFError) as exc:
        error_console.print(f"[red]Error:[/red] {exc}")
        return 1

    return 0
