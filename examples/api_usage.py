"""Use SENTINEL modules directly from Python."""

from pathlib import Path

from sentinel.core.engine import SentinelEngine
from sentinel.reports.exporters import export_json
from sentinel.utils.formatting import format_bytes


def main() -> None:
    target = Path("examples").resolve()
    result = SentinelEngine().scan(target, max_files=100)

    print(f"Inspected {result.files_scanned} files")
    print(f"Total size: {format_bytes(result.total_bytes)}")
    print(f"Read errors: {len(result.errors)}")

    output = export_json(result, Path("reports") / "example-scan.json")
    print(f"Report written to: {output}")


if __name__ == "__main__":
    main()
