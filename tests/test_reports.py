from __future__ import annotations

import json
from pathlib import Path

from sentinel.core.models import Finding, ScanResult
from sentinel.reports.exporters import export_html, export_json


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
