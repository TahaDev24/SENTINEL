# Contributing to SENTINEL

Thanks for considering a contribution. SENTINEL aims to remain focused, maintainable, local-first, and safe by default.

## Development setup

```bash
git clone https://github.com/TahaDev24/SENTINEL.git
cd SENTINEL
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate

python -m pip install -e ".[dev]"
```

## Before opening a pull request

Format changed Python files, then run the checks:

```bash
ruff format .
ruff check .
pytest
```

## Guidelines

1. Keep each pull request focused on one concern.
2. Add or update tests for behavior changes.
3. Document new commands, options, and limitations.
4. Use type hints for public functions.
5. Never commit passwords, tokens, private data, or machine-specific reports.
6. Keep inspection read-only; do not add destructive cleanup or stealth behavior.
7. Do not describe heuristic flags as confirmed malware detections.
8. Preserve compatibility with the supported Python versions.

## Pull requests

Explain the motivation, summarize user-visible changes, list tests that were run, and mention any known limitations. Small, reviewable pull requests are easier to maintain.
