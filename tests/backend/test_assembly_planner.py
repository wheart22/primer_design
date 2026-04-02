from app.domain.assembly_planner import build_insert_plans
from app.domain.sequence_utils import reverse_complement
from app.schemas.primer_design import BackboneInput, InsertRow


def test_build_insert_plans_uses_backbone_ends_for_single_insert() -> None:
    backbone = BackboneInput(name="demo", sequence="AAACCCGGGTTTAAACCCGGGTTT")
    rows = [
        InsertRow(
            construct_name="construct_A",
            group_id="G1",
            insert_name="insert_1",
            order=1,
            sequence="ATGCGTACGTTAGCTAGCTA",
            orientation="+",
        )
    ]

    plans = build_insert_plans(backbone, rows, homology_length=6)

    assert len(plans) == 1
    assert plans[0].forward_homology == backbone.sequence[-6:]
    assert plans[0].reverse_homology == reverse_complement(backbone.sequence[:6])


def test_build_insert_plans_for_multi_insert_group() -> None:
    backbone = BackboneInput(name="demo", sequence="AAACCCGGGTTTAAACCCGGGTTTAAACCCGGGTTT")
    rows = [
        InsertRow(
            construct_name="construct_A",
            group_id="G1",
            insert_name="insert_1",
            order=1,
            sequence="ATGCGTACGTTAGCTAGCTA",
            orientation="+",
        ),
        InsertRow(
            construct_name="construct_A",
            group_id="G1",
            insert_name="insert_2",
            order=2,
            sequence="GGATCCGATCGTAGCTAACG",
            orientation="+",
        ),
    ]

    plans = build_insert_plans(backbone, rows, homology_length=6)

    assert len(plans) == 2
    assert plans[0].forward_homology == backbone.sequence[-6:]
    assert plans[0].reverse_homology == reverse_complement(rows[1].sequence[:6])
    assert plans[1].forward_homology == rows[0].sequence[-6:]
    assert plans[1].reverse_homology == reverse_complement(backbone.sequence[:6])
