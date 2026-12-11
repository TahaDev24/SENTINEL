from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from sentinel.scanners.files import scan_directory


def test_scan_collects_hashes_and_review_flags(tmp_path: Path) -> None:
    nested = tmp_path / "nested"
    nested.mkdir()
    content = b"sentinel test content"
    (nested / "sample.sh").write_bytes(content)
    (tmp_path / ".hidden").write_text("private name", encoding="utf-8")

    result = scan_directory(tmp_path)

    assert result.files_scanned == 2
    assert result.total_bytes == len(content) + len("private name")
    by_name = {Path(item.path).name: item for item in result.findings}
    assert by_name["sample.sh"].sha256 == hashlib.sha256(content).hexdigest()
    assert "executable_or_script_extension" in by_name["sample.sh"].flags
    assert "hidden_name" in by_name[".hidden"].flags
    assert all(not Path(item.path).is_absolute() for item in result.findings)


def test_scan_respects_max_files(tmp_path: Path) -> None:
    for index in range(5):
        (tmp_path / f"{index}.txt").write_text(str(index), encoding="utf-8")

    result = scan_directory(tmp_path, max_files=2)

    assert result.files_scanned == 2
    assert len(result.findings) == 2


def test_scan_skips_symlink_files(tmp_path: Path) -> None:
    target = tmp_path / "target.txt"
    target.write_text("target", encoding="utf-8")
    link = tmp_path / "linked.txt"

    try:
        link.symlink_to(target)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are not available in this environment")

    result = scan_directory(tmp_path)

    assert [item.path for item in result.findings] == ["target.txt"]


def test_scan_rejects_non_directory(tmp_path: Path) -> None:
    file_path = tmp_path / "file.txt"
    file_path.write_text("content", encoding="utf-8")

    with pytest.raises(NotADirectoryError):
        scan_directory(file_path)


def test_scan_validates_limits(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        scan_directory(tmp_path, max_files=0)
    with pytest.raises(ValueError):
        scan_directory(tmp_path, max_file_size_bytes=0)


def test_scan_supports_include_and_exclude_globs(tmp_path: Path) -> None:
    (tmp_path / "keep.py").write_text("print('ok')", encoding="utf-8")
    (tmp_path / "skip.py").write_text("print('skip')", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("notes", encoding="utf-8")

    result = scan_directory(tmp_path, include=("*.py",), exclude=("skip.py",))

    assert [item.path for item in result.findings] == ["keep.py"]
    assert result.files_scanned == 1
