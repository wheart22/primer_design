from __future__ import annotations

from dataclasses import dataclass

from app.domain.gc_checker import gc_in_range
from app.domain.sequence_utils import (
    gc_percent,
    has_long_homopolymer,
    has_three_prime_gc_clamp,
    simple_self_complementarity_score,
)
from app.domain.tm_calculator import calculate_tm
from app.schemas.primer_design import PrimerSettings


@dataclass
class PrimerCandidate:
    anneal_sequence: str
    tm: float
    gc_percent: float
    warnings: list[str]


def build_candidate(sequence: str, settings: PrimerSettings) -> PrimerCandidate:
    tm = calculate_tm(sequence)
    gc = gc_percent(sequence)
    warnings: list[str] = []

    if not gc_in_range(sequence, settings.min_gc_percent, settings.max_gc_percent):
        warnings.append("GC% 不在推荐范围内")
    if not settings.target_tm_min <= tm <= settings.target_tm_max:
        warnings.append("Tm 不在推荐范围内")
    if has_long_homopolymer(sequence):
        warnings.append("存在较长同聚碱基重复")
    if not has_three_prime_gc_clamp(sequence):
        warnings.append("3' 端缺少 GC clamp")
    if simple_self_complementarity_score(sequence) > 3:
        warnings.append("可能存在较高自互补风险")

    return PrimerCandidate(
        anneal_sequence=sequence,
        tm=tm,
        gc_percent=gc,
        warnings=warnings,
    )


def choose_anneal_candidate(
    template_sequence: str,
    settings: PrimerSettings,
    reverse: bool = False,
    min_length: int | None = None,
) -> PrimerCandidate:
    best_candidate: PrimerCandidate | None = None
    best_penalty: tuple[int, float] | None = None
    requested_min_length = min_length or settings.insert_min_anneal_length
    available_length = len(template_sequence)
    start_length = min(requested_min_length, available_length)
    end_length = min(max(requested_min_length, settings.max_anneal_length), available_length)

    for length in range(start_length, end_length + 1):
        anneal = template_sequence[-length:] if reverse else template_sequence[:length]
        candidate = build_candidate(anneal, settings)
        penalty = (len(candidate.warnings), abs(candidate.tm - (settings.target_tm_min + settings.target_tm_max) / 2))
        if best_penalty is None or penalty < best_penalty:
            best_candidate = candidate
            best_penalty = penalty

    if best_candidate is None:
        raise ValueError("无法生成引物候选")

    return best_candidate
