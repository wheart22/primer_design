from __future__ import annotations

from app.domain.sequence_utils import gc_percent


def gc_in_range(sequence: str, min_gc_percent: float, max_gc_percent: float) -> bool:
    gc = gc_percent(sequence)
    return min_gc_percent <= gc <= max_gc_percent
