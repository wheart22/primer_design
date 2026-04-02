from __future__ import annotations

DNA_COMPLEMENT = str.maketrans({"A": "T", "T": "A", "C": "G", "G": "C"})
VALID_BASES = set("ATCG")


class SequenceValidationError(ValueError):
    pass


def sanitize_sequence(sequence: str) -> str:
    normalized = "".join(sequence.split()).upper()
    if not normalized:
        raise SequenceValidationError("序列不能为空")
    invalid = sorted(set(normalized) - VALID_BASES)
    if invalid:
        raise SequenceValidationError(f"序列包含非法字符: {''.join(invalid)}")
    return normalized


def reverse_complement(sequence: str) -> str:
    sanitized = sanitize_sequence(sequence)
    return sanitized.translate(DNA_COMPLEMENT)[::-1]


def gc_percent(sequence: str) -> float:
    sanitized = sanitize_sequence(sequence)
    gc_count = sum(1 for base in sanitized if base in {"G", "C"})
    return round(gc_count / len(sanitized) * 100, 2)


def has_long_homopolymer(sequence: str, max_run: int = 4) -> bool:
    sanitized = sanitize_sequence(sequence)
    run = 1
    for index in range(1, len(sanitized)):
        if sanitized[index] == sanitized[index - 1]:
            run += 1
            if run > max_run:
                return True
        else:
            run = 1
    return False


def has_three_prime_gc_clamp(sequence: str) -> bool:
    sanitized = sanitize_sequence(sequence)
    return sanitized[-1] in {"G", "C"}


def simple_self_complementarity_score(sequence: str, window: int = 4) -> int:
    sanitized = sanitize_sequence(sequence)
    reverse = reverse_complement(sanitized)
    score = 0
    for index in range(len(sanitized) - window + 1):
        fragment = sanitized[index : index + window]
        if fragment in reverse:
            score += 1
    return score
