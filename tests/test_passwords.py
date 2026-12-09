from sentinel.scanners.passwords import assess_password


def test_common_password_gets_low_score() -> None:
    result = assess_password("password123")

    assert result.score == 0
    assert any("common passwords" in hint for hint in result.suggestions)


def test_long_varied_password_gets_higher_heuristic_score() -> None:
    result = assess_password("A-longer-Example-9!Phrase")

    assert result.score >= 6
    assert result.label in {"Good", "Strong heuristic result"}


def test_empty_password_is_handled() -> None:
    result = assess_password("")

    assert result.score == 0
    assert result.suggestions


def test_non_string_input_is_rejected() -> None:
    try:
        assess_password(None)  # type: ignore[arg-type]
    except TypeError as error:
        assert "string" in str(error)
    else:
        raise AssertionError("Expected TypeError")
