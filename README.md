<!-- SENTINEL / Project README -->

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=venom&height=190&color=0:0B1218,48:172B38,100:345263&text=SENTINEL&fontColor=EAF2F5&fontSize=66&fontAlignY=45&desc=SYSTEM%20INTELLIGENCE%20%2F%20DEFENSIVE%20TOOLKIT&descAlignY=70&descSize=13&animation=fadeIn" width="100%" alt="SENTINEL animated banner">

[![Tests](https://github.com/TahaDev24/SENTINEL/actions/workflows/tests.yml/badge.svg)](https://github.com/TahaDev24/SENTINEL/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-C5D3DC)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-52616B)](#)
[![Code style: Ruff](https://img.shields.io/badge/code%20style-Ruff-D7A96B)](https://docs.astral.sh/ruff/)

**A modular, local-first toolkit for system visibility and read-only file review.**

SENTINEL brings system telemetry, file inventory, password-hygiene checks, and portable reports into one consistent Python command-line interface.

[Quick start](#-quick-start) · [Capabilities](#-capabilities) · [Documentation](docs/) · [Contributing](CONTRIBUTING.md)

</div>

---

## ◈ Project overview

SENTINEL is a defensive system-intelligence toolkit for computers you own or are explicitly authorized to administer. It combines focused utilities behind a small, extensible Python package.

The project is designed around three principles:

- **Read-only by default:** inspection does not modify files, processes, or system configuration.
- **Local-first:** collected data and password checks stay on the machine unless you deliberately share an exported report.
- **Honest findings:** heuristic flags are review hints, never proof that a file is malicious.

## ✦ Capabilities

| Component | Purpose | Result |
|---|---|---|
| System monitor | CPU, memory, disk and platform snapshot | Terminal metrics |
| File inspector | Recursive file inventory and SHA-256 fingerprints | Structured findings |
| Password checker | Local password-hygiene estimate | Score and improvement guidance |
| Report engine | JSON and standalone HTML exports | Portable reports |
| Core engine | Coordinates modules and shared data models | Consistent results |

### Built-in safeguards

- File inspection does not execute files or upload their contents.
- Symbolic links are skipped during directory traversal.
- Password input is hidden in the terminal and is not included in reports or logs.
- Extension and size flags are descriptive review signals, not malware detection.
- No automatic cleanup, process termination, exploitation, or remote scanning.

## ⌁ Architecture

```mermaid
flowchart TD
    CLI["SENTINEL CLI"] --> CORE["Core Engine"]
    CLI --> PASS["Password Hygiene"]
    CORE --> FILES["File Inspector"]
    CORE --> SYSTEM["System Monitor"]
    FILES --> MODEL["Shared Result Models"]
    SYSTEM --> MODEL
    PASS --> MODEL
    MODEL --> EXPORT["Report Engine"]
    EXPORT --> JSON["JSON"]
    EXPORT --> HTML["Standalone HTML"]
```

## ⚡ Quick start

### Requirements

- Python **3.10 or newer**
- Windows, Linux, or macOS
- Read permission for the directory being inspected

### Install from source

```bash
git clone https://github.com/TahaDev24/SENTINEL.git
cd SENTINEL

python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

### Run

```bash
# List all commands
sentinel --help

# Inspect current system health
sentinel system

# Review a directory without modifying it
sentinel scan ./examples

# Export a JSON report
sentinel scan ./examples --format json --output reports/scan.json

# Export a standalone HTML report
sentinel scan ./examples --format html --output reports/scan.html

# Check password hygiene locally (input is hidden)
sentinel password-check
```

You can also launch the package without installing the console command:

```bash
python -m sentinel --help
```

## 🧭 Command reference

| Command | Description |
|---|---|
| `sentinel system` | Display a point-in-time system resource snapshot |
| `sentinel scan PATH` | Inventory files under a directory |
| `sentinel password-check` | Estimate password hygiene locally |
| `sentinel --version` | Display the installed version |
| `sentinel --help` | Display command help |

### Scan options

| Option | Description |
|---|---|
| `--format text` | Human-readable terminal output (default) |
| `--format json` | JSON output |
| `--format html` | Standalone HTML report |
| `--output FILE` | Write the report to a file |
| `--max-files N` | Stop after inspecting at most N regular files |
| `--max-file-size-mb N` | Add a review flag to files larger than N MiB |

HTML output requires `--output`. The scanner reports read errors and returns a non-zero exit status if any occur.

## 🗂️ Repository layout

```text
SENTINEL/
├── .github/
│   └── workflows/
│       └── tests.yml
├── sentinel/
│   ├── core/
│   │   ├── engine.py
│   │   └── models.py
│   ├── scanners/
│   │   ├── files.py
│   │   └── passwords.py
│   ├── monitoring/
│   │   └── system.py
│   ├── reports/
│   │   └── exporters.py
│   ├── utils/
│   │   └── formatting.py
│   ├── cli.py
│   └── __main__.py
├── tests/
├── docs/
├── examples/
├── README.md
├── LICENSE
└── pyproject.toml
```

## 🧪 Development

Install the development dependencies:

```bash
python -m pip install -e ".[dev]"
```

Before committing Python changes, run the formatter, lint checks, and tests:

```bash
ruff format .
ruff check .
pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow and pull-request expectations.

## 🛣️ Roadmap

- [x] Modular Python package and CLI
- [x] Read-only file inventory with SHA-256
- [x] System resource snapshot
- [x] Local password-hygiene estimator
- [x] JSON and standalone HTML exports
- [x] Automated tests and CI workflow
- [ ] Optional CSV report export
- [ ] Configurable ignore patterns
- [ ] Versioned release artifacts

Roadmap items that are not checked are planned work, not implemented features.

## 🔐 Security and privacy

Use SENTINEL only on systems and directories you own or are authorized to inspect. Review flags are heuristic and must not be interpreted as a malware verdict. See [docs/SECURITY.md](docs/SECURITY.md) for scope, data handling, and limitations.

## 👤 Maintainer

**Taha Hesaraki** · [@TahaDev24](https://github.com/TahaDev24)

---

<div align="center">

**SENTINEL** · Observe clearly. Review carefully.

<sub>Built with Python · Released under the MIT License</sub>

</div>
