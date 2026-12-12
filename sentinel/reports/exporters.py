"""JSON, CSV, and self-contained HTML report exporters."""

from __future__ import annotations

import csv
import html
import json
from pathlib import Path
from typing import Any

from sentinel.core.models import ScanResult


def scan_to_dict(result: ScanResult) -> dict[str, Any]:
    """Return the versioned JSON representation of a scan."""
    return {
        "tool": "SENTINEL",
        "schema_version": "1.0",
        "report_type": "directory_scan",
        **result.to_dict(),
    }


def export_json(result: ScanResult, destination: str | Path) -> Path:
    """Write a UTF-8 JSON report and return its path."""
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(scan_to_dict(result), indent=2, ensure_ascii=False)
    path.write_text(payload + "\n", encoding="utf-8")
    return path


def export_csv(result: ScanResult, destination: str | Path) -> Path:
    """Write a spreadsheet-friendly inventory with one row per scanned file."""
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=("path", "size_bytes", "sha256", "flags", "modified_at"),
        )
        writer.writeheader()
        for finding in result.findings:
            writer.writerow(
                {
                    "path": finding.path,
                    "size_bytes": finding.size_bytes,
                    "sha256": finding.sha256,
                    "flags": ";".join(finding.flags),
                    "modified_at": finding.modified_at or "",
                }
            )
    return path


def export_html(result: ScanResult, destination: str | Path) -> Path:
    """Write a standalone HTML report with escaped untrusted file metadata."""
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)

    rows: list[str] = []
    for finding in result.findings:
        flags = ", ".join(finding.flags) if finding.flags else "—"
        rows.append(
            "<tr>"
            f"<td>{html.escape(finding.path)}</td>"
            f"<td>{finding.size_bytes:,}</td>"
            f"<td><code>{html.escape(finding.sha256)}</code></td>"
            f"<td>{html.escape(flags)}</td>"
            "</tr>"
        )

    table_rows = "\n".join(rows) or '<tr><td colspan="4">No files found.</td></tr>'
    errors = "".join(f"<li>{html.escape(error)}</li>" for error in result.errors)
    error_section = f"<h2>Read errors</h2><ul>{errors}</ul>" if errors else ""

    document = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SENTINEL | Directory review</title>
<style>
:root{{--bg:#0b1117;--panel:#111b24;--line:#263746;--text:#e7eef3;--muted:#91a4b2;--accent:#77c7b5}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:15px/1.6 system-ui,sans-serif}}
main{{max-width:1120px;margin:48px auto;padding:0 22px}}header{{padding:28px;border:1px solid var(--line);border-radius:18px;background:linear-gradient(130deg,#142431,#101820)}}
h1{{margin:0;font-size:34px;letter-spacing:.08em}}.muted{{color:var(--muted)}}.stats{{display:flex;gap:12px;flex-wrap:wrap;margin:20px 0}}
.card{{padding:16px 20px;background:var(--panel);border:1px solid var(--line);border-radius:12px;min-width:150px}}
.card strong{{display:block;font-size:24px;color:var(--accent)}}.table-wrap{{overflow:auto;border:1px solid var(--line);border-radius:14px}}
table{{width:100%;border-collapse:collapse;min-width:760px}}th,td{{padding:13px 15px;text-align:left;border-bottom:1px solid var(--line);overflow-wrap:anywhere}}
th{{color:var(--muted);background:var(--panel)}}td code{{font-size:12px}}.notice{{margin-top:22px;padding:14px;border-left:3px solid var(--accent);background:var(--panel);color:var(--muted)}}
</style>
</head>
<body><main>
<header><h1>SENTINEL</h1><div class="muted">LOCAL SYSTEM INTELLIGENCE · DIRECTORY REVIEW</div>
<p class="muted">Root: {html.escape(result.root)}</p></header>
<section class="stats">
<div class="card"><strong>{result.files_scanned:,}</strong>Files scanned</div>
<div class="card"><strong>{result.total_bytes:,}</strong>Total bytes</div>
<div class="card"><strong>{len(result.errors):,}</strong>Read errors</div>
<div class="card"><strong>{sum(bool(item.flags) for item in result.findings):,}</strong>Review flags</div>
</section>
<h2>File inventory</h2><div class="table-wrap"><table><thead><tr>
<th>Relative path</th><th>Bytes</th><th>SHA-256</th><th>Review flags</th>
</tr></thead><tbody>{table_rows}</tbody></table></div>
{error_section}
<div class="notice">Flags are heuristic review hints only. They are not malware detections or a security verdict.
This report was generated locally by SENTINEL. File contents are not embedded.</div>
<p class="muted">Started: {html.escape(result.started_at)} · Finished: {html.escape(result.finished_at)}</p>
</main></body></html>"""
    path.write_text(document, encoding="utf-8")
    return path
