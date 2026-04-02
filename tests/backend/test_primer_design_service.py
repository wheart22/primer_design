from app.domain.sequence_utils import reverse_complement
from app.schemas.primer_design import BackboneInput, InsertRow, PrimerDesignRequest, PrimerSettings
from app.services.import_parser import parse_pasted_text
from app.services.primer_design_service import dedupe_backbone_results, design_primers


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
                construct_name="plasmid_A",
                group_id="G2",
                insert_name="insert_beta_1",
                order=1,
                sequence="ATGCGTACGTTAGCTAGCTAGGCTAACCGGTTA",
                orientation="+",
            ),
            InsertRow(
                construct_name="plasmid_A",
                group_id="G2",
                insert_name="insert_beta_2",
                order=2,
                sequence="GGATCCGATCGTAGCTAGCTAACCGGTTAAGCTT",
                orientation="+",
            ),
        ],
        settings=PrimerSettings(),
    )


def test_design_primers_generates_insert_and_backbone_pairs() -> None:
    response = design_primers(build_request())

    assert response.summary["construct_count"] == 2
    assert response.summary["insert_count"] == 3
    assert response.summary["primer_count"] == 10
    assert len(response.results) == 10
    assert {result.primer_role for result in response.results} == {"F", "R"}
    assert {result.template_type for result in response.results} == {"insert", "backbone"}

    insert_alpha_results = [result for result in response.results if result.group_id == "G1"]
    assert len(insert_alpha_results) == 4
    assert {result.primer_name for result in insert_alpha_results} == {
        "demo_insert_alpha_1_F",
        "demo_insert_alpha_1_R",
        "demo_backbone_F",
        "demo_backbone_R",
    }
    assert {result.primer_target for result in insert_alpha_results} == {"insert_alpha", "backbone"}

    backbone_results = [result for result in response.results if result.template_type == "backbone"]
    assert len(backbone_results) == 4
    assert {result.primer_name for result in backbone_results} == {"demo_backbone_F", "demo_backbone_R"}
    assert len({result.anneal_sequence for result in backbone_results if result.primer_role == "F"}) == 1
    assert len({result.anneal_sequence for result in backbone_results if result.primer_role == "R"}) == 1
    assert all(result.homology_arm_sequence == "" for result in backbone_results)


def test_design_primers_rejects_duplicate_order() -> None:
    request = build_request()
    request.inserts.append(
        InsertRow(
            construct_name="plasmid_A",
            group_id="G2",
            insert_name="duplicate_insert",
            order=2,
            sequence="ATGCATGCATGCATGCATGC",
            orientation="+",
        )
    )

    try:
        design_primers(request)
    except ValueError as exc:
        assert "重复 order" in str(exc)
    else:
        raise AssertionError("expected duplicate order to raise")


def test_design_primers_supports_separate_mode_rows() -> None:
    request = build_request()
    request.inserts = parse_pasted_text("ATGCATGC\nGGCCGGCC\nTTAATTAA", assembly_mode="separate")

    response = design_primers(request)

    assert response.summary["construct_count"] == 3
    assert response.summary["insert_count"] == 3
    assert response.summary["primer_count"] == 12
    assert {result.group_id for result in response.results} == {"G1", "G2", "G3"}

    backbone_results = [result for result in response.results if result.template_type == "backbone"]
    assert len(backbone_results) == 6
    assert len({result.anneal_sequence for result in backbone_results if result.primer_role == "F"}) == 1
    assert len({result.anneal_sequence for result in backbone_results if result.primer_role == "R"}) == 1


def test_design_primers_supports_combined_mode_rows() -> None:
    request = build_request()
    request.inserts = parse_pasted_text("ATGCATGC\nGGCCGGCC\nTTAATTAA", assembly_mode="combined")

    response = design_primers(request)

    assert response.summary == {"construct_count": 1, "insert_count": 3, "primer_count": 8}
    assert {result.group_id for result in response.results} == {"G1"}
    assert {result.construct_name for result in response.results} == {"pasted_construct"}
    assert {result.insert_name for result in response.results} == {"insert_1", "insert_2", "insert_3", "backbone"}
    assert [row.order for row in request.inserts] == [1, 2, 3]
    backbone_results = [result for result in response.results if result.template_type == "backbone"]
    assert len(backbone_results) == 2
    assert {result.primer_name for result in backbone_results} == {"demo_backbone_F", "demo_backbone_R"}
    assert len({result.anneal_sequence for result in backbone_results if result.primer_role == "F"}) == 1
    assert len({result.anneal_sequence for result in backbone_results if result.primer_role == "R"}) == 1


def test_dedupe_backbone_results_keeps_one_shared_pair() -> None:
    request = build_request()
    request.inserts = parse_pasted_text("ATGCATGC\nGGCCGGCC\nTTAATTAA", assembly_mode="separate")

    response = design_primers(request)
    deduped = dedupe_backbone_results(response.results)

    assert len(response.results) == 12
    assert len(deduped) == 8
    backbone_results = [result for result in deduped if result.template_type == "backbone"]
    assert len(backbone_results) == 2
    assert {result.primer_name for result in backbone_results} == {"demo_backbone_F", "demo_backbone_R"}
    assert len({result.anneal_sequence for result in backbone_results if result.primer_role == "F"}) == 1
    assert len({result.anneal_sequence for result in backbone_results if result.primer_role == "R"}) == 1
    assert len([result for result in deduped if result.template_type == "insert"]) == 6


def test_design_primers_adds_order_to_multi_insert_primer_names() -> None:
    request = build_request()

    response = design_primers(request)

    insert_results = [result for result in response.results if result.template_type == "insert" and result.group_id == "G2"]
    assert {result.primer_name for result in insert_results} == {
        "demo_insert_beta_1_1_F",
        "demo_insert_beta_1_1_R",
        "demo_insert_beta_2_2_F",
        "demo_insert_beta_2_2_R",
    }


def test_design_primers_uses_split_min_anneal_length_settings() -> None:
    request = build_request()
    request.settings = PrimerSettings(insert_min_anneal_length=22, backbone_min_anneal_length=26, max_anneal_length=30)

    response = design_primers(request)

    insert_results = [result for result in response.results if result.template_type == "insert"]
    backbone_results = [result for result in response.results if result.template_type == "backbone"]
    assert min(result.anneal_length for result in insert_results) >= 22
    assert min(result.anneal_length for result in backbone_results) >= 26


def test_design_primers_uses_backbone_three_prime_for_first_insert_homology() -> None:
    request = build_request()
    response = design_primers(request)
    insert_alpha_forward = next(
        result
        for result in response.results
        if result.template_type == "insert" and result.insert_name == "insert_alpha" and result.primer_role == "F"
    )
    insert_alpha_reverse = next(
        result
        for result in response.results
        if result.template_type == "insert" and result.insert_name == "insert_alpha" and result.primer_role == "R"
    )

    backbone_sequence = request.backbone.sequence
    homology_length = request.settings.homology_length

    assert insert_alpha_forward.homology_arm_sequence == backbone_sequence[-homology_length:]
    assert insert_alpha_reverse.homology_arm_sequence == reverse_complement(backbone_sequence[:homology_length])
