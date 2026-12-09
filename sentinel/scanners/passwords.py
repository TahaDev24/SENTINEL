"""Local password-hygiene estimator; no network calls or storage."""

from __future__ import annotations

from dataclasses import dataclass

_COMMON_PASSWORDS = {
    "123456",
    "12345678",
    "letmein",
    "password",
    "password123",
    "qwerty",
}


@dataclass(slots=True)
class PasswordAssessment:
    """A small heuristic assessment with actionable suggestions."""

    score: int
    label: str
    suggestions: list[str]

    def to_dict(self) -> dict[str, object]:
        return {
            "score": self.score,
            "label": self.label,
            "suggestions": list(self.suggestions),
        }


def assess_password(password: str) -> PasswordAssessment:
    """Estimate basic password hygiene without storing or transmitting input.

    This deliberately simple score is not a crack-time prediction, entropy
    measurement, or breach-database check.
    """
    if not isinstance(password, str):
        raise TypeError("password must be a string")

    suggestions: list[str] = []
    length = len(password)

    if length >= 16:
        length_score = 3
    elif length >= 12:
        length_score = 2
    elif length >= 8:
        length_score = 1
    else:
        length_score = 0
        suggestions.append("Use a longer password or passphrase (12+ characters).")

    categories = (
        any(char.islower() for char in password),
        any(char.isupper() for char in password),
        any(char.isdigit() for char in password),
        any(not char.isalnum() for char in password),
    )
    category_score = sum(categories)

    if category_score < 3:
        suggestions.append("Use a broader character mix or choose a longer passphrase.")

    score = length_score + category_score

    if password.lower() in _COMMON_PASSWORDS:
        score = 0
        suggestions.append("Avoid common passwords and predictable sequences.")
    elif length and len(set(password)) <= 3:
        score -= 2
        suggestions.append("Avoid highly repetitive characters.")

    score = max(0, min(7, score))

    if score <= 2:
        label = "Needs improvement"
    elif score <= 4:
        label = "Fair"
    elif score <= 6:
        label = "Good"
    else:
        label = "Strong heuristic result"

    if not suggestions:
        suggestions.append(
            "Good baseline. Use a unique password and enable multi-factor authentication."
        )

    return PasswordAssessment(score=score, label=label, suggestions=suggestions)
