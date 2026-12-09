import pytest

from sentinel.utils.formatting import format_bytes


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (0, "0.0 B"),
        (512, "512.0 B"),
        (1024, "1.0 KiB"),
        (1024 * 1024, "1.0 MiB"),
    ],
)
def test_format_bytes(value: int, expected: str) -> None:
    assert format_bytes(value) == expected


def test_format_bytes_rejects_negative_values() -> None:
    with pytest.raises(ValueError):
        format_bytes(-1)
