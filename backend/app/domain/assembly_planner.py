from __future__ import annotations

from dataclasses import dataclass

from app.domain.sequence_utils import reverse_complement, sanitize_sequence
from app.schemas.primer_design import BackboneInput, InsertRow


@dataclass
class InsertPlan:
    construct_name: str
    group_id: str
    insert_name: str
    order: int
    oriented_sequence: str
    forward_homology: str
    reverse_homology: str


def orient_sequence(sequence: str, orientation: str) -> str:
    return reverse_complement(sequence) if orientation == "-" else sanitize_sequence(sequence)


def build_insert_plans(backbone: BackboneInput, rows: list[InsertRow], homology_length: int) -> list[InsertPlan]:
    backbone_sequence = sanitize_sequence(backbone.sequence)
    left_arm = backbone_sequence[:homology_length]
    right_arm = backbone_sequence[-homology_length:]

    ordered_rows = sorted(rows, key=lambda row: row.order)
    plans: list[InsertPlan] = []

    for index, row in enumerate(ordered_rows):
        oriented_sequence = orient_sequence(row.sequence, row.orientation)
        if index == 0:
            forward_homology = right_arm
        else:
            previous = orient_sequence(ordered_rows[index - 1].sequence, ordered_rows[index - 1].orientation)
            forward_homology = previous[-homology_length:]

        if index == len(ordered_rows) - 1:
            reverse_homology = reverse_complement(left_arm)
        else:
            next_sequence = orient_sequence(ordered_rows[index + 1].sequence, ordered_rows[index + 1].orientation)
            reverse_homology = reverse_complement(next_sequence[:homology_length])

        plans.append(
            InsertPlan(
                construct_name=row.construct_name,
                group_id=row.group_id,
                insert_name=row.insert_name,
                order=row.order,
                oriented_sequence=oriented_sequence,
                forward_homology=forward_homology,
                reverse_homology=reverse_homology,
            )
        )

    return plans
