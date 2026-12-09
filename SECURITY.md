# Security Policy

## Supported versions

Security fixes are applied to the latest development branch. Until a stable release is published, no older release line is guaranteed to receive fixes.

## Reporting a vulnerability

Please do not publish credentials, private files, personal data, or an exploitable proof of concept in a public issue.

Use GitHub's private vulnerability reporting feature when it is enabled for this repository. Otherwise, contact the maintainer through the GitHub profile and include:
- A concise description of the affected component.
- The impact and conditions required to reproduce the issue.
- A safe, minimal reproduction that contains no real secrets or personal data.

## Scope and safe use

SENTINEL is a local defensive utility. It does not provide malware verdicts, network exploitation, persistence, stealth, or automatic remediation. File flags are heuristic review hints only.

Users should run it only on systems and directories they own or are explicitly authorized to inspect. Reports may contain local paths, hostnames, file metadata, and hashes; review them before sharing.
