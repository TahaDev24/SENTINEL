from __future__ import annotations

import csv
import json
from pathlib import Path

from sentinel.core.models import Finding, ScanResult
from sentinel.reports.exporters import export_csv, export_html, export_json


def sample_result() -> ScanResult:
    return ScanResult(
        root="/tmp/example",
        started_at="2026-01-01T00:00:00+00:00",
        finished_at="2026-01-01T00:00:01+00:00",
        files_scanned=1,
        total_bytes=4,
        findings=[
            Finding(
                path="<script>alert(1)</script>.txt",
                size_bytes=4,
                sha256="a" * 64,
                flags=["hidden_name"],
                modified_at="2026-01-01T00:00:00+00:00",
            )
        ],
    )


def test_json_export_is_valid_and_versioned(tmp_path: Path) -> None:
    destination = export_json(sample_result(), tmp_path / "nested" / "report.json")
    payload = json.loads(destination.read_text(encoding="utf-8"))

    assert payload["tool"] == "SENTINEL"
    assert payload["schema_version"] == "1.0"
    assert payload["files_scanned"] == 1


def test_html_export_escapes_file_metadata(tmp_path: Path) -> None:
    destination = export_html(sample_result(), tmp_path / "report.html")
    document = destination.read_text(encoding="utf-8")

    assert "&lt;script&gt;" in document
    assert "<script>alert(1)</script>" not in document
    assert "File contents are not embedded" in document


def test_csv_export_contains_inventory_fields(tmp_path: Path) -> None:
    destination = export_csv(sample_result(), tmp_path / "nested" / "report.csv")
    with destination.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))

    assert rows == [
        {
            "path": "<script>alert(1)</script>.txt",
            "size_bytes": "4",
            "sha256": "a" * 64,
            "flags": "hidden_name",
            "modified_at": "2026-01-01T00:00:00+00:00",
        }
    ]


def test_csv_cli_requires_output_path(tmp_path: Path, capsys) -> None:
    from sentinel.cli import main

    exit_code = main(["scan", str(tmp_path), "--format", "csv"])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "--output is required" in captured.err


def test_csv_cli_writes_report(tmp_path: Path, capsys) -> None:
    from sentinel.cli import main

    (tmp_path / "sample.txt").write_text("data", encoding="utf-8")
    destination = tmp_path / "inventory.csv"

    exit_code = main(["scan", str(tmp_path), "--format", "csv", "--output", str(destination)])
    output = capsys.readouterr().out

    assert exit_code == 0
    assert destination.exists()
    assert "CSV report saved" in output
