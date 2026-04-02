from app.domain.tm_calculator import calculate_tm


def test_calculate_tm_for_short_sequence() -> None:
    assert calculate_tm("ATGCATGC") == 24


def test_calculate_tm_for_long_sequence() -> None:
    assert round(calculate_tm("ATGCGTACGTTAGCTAGCTA"), 2) == 49.73
