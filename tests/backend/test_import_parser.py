from app.services.import_parser import build_preview, parse_import_file, parse_pasted_text


FULL_CSV_CONTENT = b"construct_name,group_id,insert_name,order,sequence,orientation\nplasmid_A,G1,insert_alpha,1,ATGCATGCATGC,+\nplasmid_A,G1,insert_beta,2,GGCCGGCCGGCC,-\n"
MINIMAL_CSV_CONTENT = b"sequence\nATGCATGCATGC\nGGCCGGCCGGCC\n"
NAME_SEQUENCE_CSV_CONTENT = b"name,sequence\nalpha,ATGCATGCATGC\nbeta,GGCCGGCCGGCC\n"
OPTIONAL_CSV_CONTENT = b"sequence,insert_name,orientation\nATGCATGCATGC,alpha,+\nGGCCGGCCGGCC,beta,\n"


def test_parse_import_file_from_full_csv() -> None:
    rows = parse_import_file("demo.csv", FULL_CSV_CONTENT)

    assert len(rows) == 2
    assert rows[0].group_id == "G1"
    assert rows[1].orientation == "-"


def test_parse_import_file_from_minimal_csv_uses_separate_mode() -> None:
    rows = parse_import_file("demo.csv", MINIMAL_CSV_CONTENT, assembly_mode="separate")

    assert len(rows) == 2
    assert rows[0].group_id == "G1"
    assert rows[0].order == 1
    assert rows[1].group_id == "G2"
    assert rows[1].order == 1
    assert rows[0].insert_name == "insert_1"


def test_parse_import_file_from_minimal_csv_uses_combined_mode() -> None:
    rows = parse_import_file("demo.csv", MINIMAL_CSV_CONTENT, assembly_mode="combined")

    assert len(rows) == 2
    assert rows[0].group_id == "G1"
    assert rows[0].order == 1
    assert rows[1].group_id == "G1"
    assert rows[1].order == 2


def test_parse_import_file_with_name_and_sequence_columns() -> None:
    rows = parse_import_file("demo.csv", NAME_SEQUENCE_CSV_CONTENT, assembly_mode="combined")

    assert len(rows) == 2
    assert rows[0].insert_name == "alpha"
    assert rows[1].insert_name == "beta"
    assert rows[0].group_id == "G1"
    assert rows[1].order == 2


def test_parse_import_file_with_optional_columns_defaults_orientation() -> None:
    rows = parse_import_file("demo.csv", OPTIONAL_CSV_CONTENT, assembly_mode="combined")

    assert rows[0].insert_name == "alpha"
    assert rows[1].insert_name == "beta"
    assert rows[1].orientation == "+"


def test_parse_pasted_text_builds_rows() -> None:
    rows = parse_pasted_text("ATGCATGC\n\nGGCCGGCC\n", assembly_mode="combined")

    assert len(rows) == 2
    assert rows[0].group_id == "G1"
    assert rows[0].order == 1
    assert rows[1].group_id == "G1"
    assert rows[1].order == 2
    assert rows[0].orientation == "+"


def test_parse_pasted_text_supports_name_and_sequence() -> None:
    rows = parse_pasted_text("alpha\tATGCATGC\nbeta\tGGCCGGCC\n", assembly_mode="combined")

    assert len(rows) == 2
    assert rows[0].insert_name == "alpha"
    assert rows[1].insert_name == "beta"


def test_parse_pasted_text_skips_name_sequence_header() -> None:
    rows = parse_pasted_text("name\tsequence\nalpha\tATGCATGC\nbeta\tGGCCGGCC\n", assembly_mode="combined")

    assert len(rows) == 2
    assert [row.insert_name for row in rows] == ["alpha", "beta"]


def test_parse_pasted_text_supports_orientation_column() -> None:
    rows = parse_pasted_text("alpha\tATGCATGC\t-\nbeta\tGGCCGGCC\t+\n", assembly_mode="combined")

    assert len(rows) == 2
    assert rows[0].orientation == "-"
    assert rows[1].orientation == "+"


def test_build_preview_contains_rows() -> None:
    rows = parse_import_file("demo.csv", FULL_CSV_CONTENT)
    preview = build_preview(rows)

    assert len(preview.preview_rows) == 2
    assert len(preview.rows) == 2
    assert preview.groups == ["G1"]
