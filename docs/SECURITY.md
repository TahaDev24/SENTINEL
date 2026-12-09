# Security, Privacy, and Limitations

## Intended use

SENTINEL is intended for defensive inspection of a machine and directories that you own or are explicitly authorized to administer.

## Read-only behavior

The current file scanner:
- Reads regular files to compute SHA-256 fingerprints.
- Collects file paths, sizes, and modification timestamps.
- Skips symbolic links during normal traversal.
- Does not execute, modify, move, or delete inspected files.

The system monitor reads operating-system resource counters. It does not change settings or terminate processes.

## Review flags are not detections

A flag such as `executable_or_script_extension`, `large_file`, or `hidden_name` is a reason a human may want to review a file. These properties are common in legitimate software and data. SENTINEL does not determine whether a file is malware.

## Password handling

The password command uses hidden terminal input. The supplied value is evaluated in memory and is not written to disk, sent over a network, or included in a report. As with any Python process, users should avoid running untrusted code in the same process environment.

The score is a basic educational heuristic. It is not a cryptographic strength proof, breach check, or cracking-time estimate.

## Report handling

Reports may include local relative paths, timestamps, sizes, hashes, hostnames, and operating-system details. Review report contents before sharing them publicly.

## Limitations

- Permission restrictions can prevent some files from being read.
- File metadata may change while a scan is running.
- A SHA-256 fingerprint identifies content; it does not establish that content is safe.
- Resource readings are point-in-time observations and may fluctuate.
- No network, process behavior, or runtime malware analysis is performed.
