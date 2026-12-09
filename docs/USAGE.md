# Usage Guide

This guide covers the supported SENTINEL commands.

## System snapshot

```bash
sentinel system
```

The command displays the current hostname, operating-system information, CPU activity, memory usage, and disk usage for the current working drive or filesystem.

## Directory review

```bash
sentinel scan ./some-directory
```

The scanner recursively inventories regular files. It records relative paths, file sizes, modification timestamps, SHA-256 fingerprints, and descriptive review flags.

### Limit the scan

```bash
sentinel scan ./some-directory --max-files 250
sentinel scan ./some-directory --max-file-size-mb 50
```

The first command stops after at most 250 regular files. The second adds a `large_file` review flag to files larger than 50 MiB; it does not skip or delete them.

### Export reports

```bash
sentinel scan ./some-directory --format json --output reports/review.json
sentinel scan ./some-directory --format html --output reports/review.html
```

JSON is suitable for programmatic use. HTML is a self-contained local report that can be opened in a browser. Reports contain metadata and hashes, not file contents.

## Password hygiene

```bash
sentinel password-check
```

Input is hidden in the terminal. The estimator checks basic length and character variety signals locally. It is intentionally simple: it does not query breach databases, estimate real-world cracking time, or replace a password manager.

Use unique passwords and enable multi-factor authentication wherever available.

## Exit codes

| Code | Meaning |
|---|---|
| `0` | Command completed without reported read errors |
| `1` | An unexpected runtime error occurred |
| `2` | Scan completed with one or more file or traversal errors |
