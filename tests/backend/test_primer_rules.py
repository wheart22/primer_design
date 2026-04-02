from app.domain.primer_rules import choose_anneal_candidate
from app.schemas.primer_design import PrimerSettings


def test_choose_anneal_candidate_returns_sequence_in_range() -> None:
    settings = PrimerSettings()
    candidate = choose_anneal_candidate("ATGCGTACGTTAGCTAGCTAGGCTA", settings)

    assert settings.insert_min_anneal_length <= len(candidate.anneal_sequence) <= settings.max_anneal_length
    assert isinstance(candidate.warnings, list)


def test_choose_anneal_candidate_uses_explicit_min_length() -> None:
    settings = PrimerSettings(insert_min_anneal_length=18, backbone_min_anneal_length=24, max_anneal_length=30)
    candidate = choose_anneal_candidate("ATGCGTACGTTAGCTAGCTAGGCTAACCGGTT", settings, min_length=24)

    assert len(candidate.anneal_sequence) >= 24
    assert len(candidate.anneal_sequence) <= settings.max_anneal_length


def test_choose_anneal_candidate_allows_min_length_above_max_setting() -> None:
    settings = PrimerSettings(insert_min_anneal_length=38, backbone_min_anneal_length=18, max_anneal_length=30)
    candidate = choose_anneal_candidate("ATGCGTACGTTAGCTAGCTAGGCTAACCGGTTAGCGATCGATGC", settings)

    assert len(candidate.anneal_sequence) >= 38


def test_choose_anneal_candidate_falls_back_to_full_template_when_min_too_long() -> None:
    settings = PrimerSettings(insert_min_anneal_length=38, backbone_min_anneal_length=18, max_anneal_length=30)
    template = "ATGCGTACGTTAGCTAGCTAGGCTA"
    candidate = choose_anneal_candidate(template, settings)

    assert candidate.anneal_sequence == template
