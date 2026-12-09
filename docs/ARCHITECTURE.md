# Architecture

SENTINEL is organized as a small Python package with clear boundaries between orchestration, collection, and presentation.

## High-level flow

```mermaid
flowchart TD
    A["CLI"] --> B["Core Engine"]
    A --> C["Password Estimator"]
    B --> D["File Scanner"]
    B --> E["System Monitor"]
    D --> F["Shared Models"]
    E --> F
    C --> F
    F --> G["Report Exporters"]
    G --> H["JSON"]
    G --> I["HTML"]
```

## Package responsibilities

| Package | Responsibility |
|---|---|
| `sentinel.core` | Shared result models and orchestration |
| `sentinel.scanners` | Read-only file inventory and password-hygiene estimate |
| `sentinel.monitoring` | Point-in-time system resource metrics |
| `sentinel.reports` | JSON and HTML serialization |
| `sentinel.utils` | Small presentation and formatting helpers |
| `sentinel.cli` | Argument parsing and terminal interaction |

## Data flow

1. The CLI validates user options and calls a focused module.
2. Collectors return typed Python data models.
3. The report layer serializes scan results without embedding file contents.
4. The CLI presents summaries and returns an exit code.

## Design constraints

- Collection modules do not mutate scanned files or system configuration.
- Password values are not part of any report model.
- File metadata and hashes are outputs, not malware verdicts.
- Presentation code should not contain collection logic.
- New collectors should be independently testable.
