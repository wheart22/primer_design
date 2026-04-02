from __future__ import annotations

from app.domain.sequence_utils import sanitize_sequence


def calculate_tm(sequence: str) -> float:
    sanitized = sanitize_sequence(sequence)
    at = sum(1 for base in sanitized if base in {"A", "T"})
    gc = len(sanitized) - at
    if len(sanitized) < 14:
        return round((at * 2) + (gc * 4), 2)
    return round(64.9 + 41 * (gc - 16.4) / len(sanitized), 2)
