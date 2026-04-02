from io import BytesIO

from openpyxl import load_workbook

from app.schemas.primer_design import BackboneInput, InsertRow, PrimerDesignRequest, PrimerSettings
from app.services.export_service import export_results_to_excel, export_results_to_snapgene_tsv
from app.services.primer_design_service import design_primers


def build_request() -> PrimerDesignRequest:
    return PrimerDesignRequest(
        backbone=BackboneInput(
            name="demo",
            sequence="ATGCGTACGTTAGCTAGCTAGGCTAACCGGTTAGCGATCGATGCTAGCTAGGATCCGGTACCGATCGTAGCTAGCTAACCGGTTAAGCTTGGATCCATCGATCGGATCCTAGGCTA",
        ),
        inserts=[
            InsertRow(
                construct_name="plasmid_A",
                group_id="G1",
                insert_name="insert_alpha",
                order=1,
                sequence="ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG",
                orientation="+",
            ),
            InsertRow(
                construct_name="plasmid_B",
                group_id="G2",
                insert_name="insert_beta",
                order=1,
                sequence="ATGCGTACGTTAGCTAGCTAGGCTAACCGGTTA",
                orientation="+",
            ),
        ],
        settings=PrimerSettings(),
    )


def test_export_results_dedupes_repeated_backbone_rows() -> None:
    response = design_primers(build_request())

    workbook = load_workbook(BytesIO(export_results_to_excel(response.results)))
    worksheet = workbook.active
    rows = list(worksheet.iter_rows(values_only=True))

    assert rows[0][:6] == (
        "construct_name",
        "group_id",
        "insert_name",
        "template_type",
        "primer_target",
        "primer_name",
    )

    data_rows = rows[1:]
    backbone_rows = [row for row in data_rows if row[3] == "backbone"]
    insert_rows = [row for row in data_rows if row[3] == "insert"]

    assert len(data_rows) == 6
    assert len(backbone_rows) == 2
    assert len(insert_rows) == 4
    assert {row[5] for row in backbone_rows} == {"demo_backbone_F", "demo_backbone_R"}


def test_export_results_keeps_all_insert_rows() -> None:
    response = design_primers(build_request())

    workbook = load_workbook(BytesIO(export_results_to_excel(response.results)))
    worksheet = workbook.active
    data_rows = list(worksheet.iter_rows(values_only=True))[1:]
    insert_rows = [row for row in data_rows if row[3] == "insert"]

    assert len(insert_rows) == 4
    assert {(row[0], row[1], row[2], row[6]) for row in insert_rows} == {
        ("plasmid_A", "G1", "insert_alpha", "F"),
        ("plasmid_A", "G1", "insert_alpha", "R"),
        ("plasmid_B", "G2", "insert_beta", "F"),
        ("plasmid_B", "G2", "insert_beta", "R"),
    }


def test_export_results_to_snapgene_tsv_contains_name_and_sequence_only() -> None:
    response = design_primers(build_request())

    lines = export_results_to_snapgene_tsv(response.results).decode("utf-8").splitlines()

    assert lines[0] == "Name\tSequence"
    assert len(lines) == 7
    assert all(line.count("\t") == 1 for line in lines)
    assert "demo_backbone_F" in {line.split("\t")[0] for line in lines[1:]}
    assert "demo_backbone_R" in {line.split("\t")[0] for line in lines[1:]}


def test_export_results_to_snapgene_tsv_uses_updated_insert_primer_names() -> None:
    request = PrimerDesignRequest(
        backbone=BackboneInput(
            name="demo",
            sequence="ATGCGTACGTTAGCTAGCTAGGCTAACCGGTTAGCGATCGATGCTAGCTAGGATCCGGTACCGATCGTAGCTAGCTAACCGGTTAAGCTTGGATCCATCGATCGGATCCTAGGCTA",
        ),
        inserts=[
            InsertRow(
                construct_name="plasmid_A",
                group_id="G1",
                insert_name="insert_alpha",
                order=1,
                sequence="ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG",
                orientation="+",
            ),
            InsertRow(
                construct_name="plasmid_A",
                group_id="G1",
                insert_name="insert_alpha",
                order=2,
                sequence="ATGCGTACGTTAGCTAGCTAGGCTAACCGGTTA",
                orientation="+",
            ),
        ],
        settings=PrimerSettings(),
    )
    response = design_primers(request)

    names = [line.split("\t")[0] for line in export_results_to_snapgene_tsv(response.results).decode("utf-8").splitlines()[1:]]

    assert "demo_insert_alpha_1_F" in names
    assert "demo_insert_alpha_1_R" in names
    assert "demo_insert_alpha_2_F" in names
    assert "demo_insert_alpha_2_R" in names
    assert "demo_insert_alpha_F" not in names
    assert "demo_insert_alpha_R" not in names
