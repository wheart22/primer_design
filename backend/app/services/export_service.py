from __future__ import annotations

import csv
from io import BytesIO, StringIO

from openpyxl import Workbook

from app.schemas.primer_design import PrimerResult
from app.services.primer_design_service import dedupe_backbone_results

EXPORT_COLUMNS = [
    "construct_name",
    "group_id",
    "insert_name",
    "template_type",
    "primer_target",
    "primer_name",
    "primer_role",
    "full_primer_sequence",
    "anneal_sequence",
    "homology_arm_sequence",
    "primer_length",
    "anneal_length",
    "homology_length",
    "gc_percent",
    "tm",
    "warnings",
]


def _result_to_row(result: PrimerResult) -> list[str | int | float]:
    data = result.model_dump()
    data["warnings"] = "; ".join(result.warnings)
    return [data[column] for column in EXPORT_COLUMNS]


def export_results_to_excel(results: list[PrimerResult]) -> bytes:
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "primers"
    worksheet.append(EXPORT_COLUMNS)
    for result in dedupe_backbone_results(results):
        worksheet.append(_result_to_row(result))

    buffer = BytesIO()
    workbook.save(buffer)
    buffer.seek(0)
    return buffer.read()


def export_results_to_snapgene_tsv(results: list[PrimerResult]) -> bytes:
    buffer = StringIO(newline="")
    writer = csv.writer(buffer, delimiter="\t", lineterminator="\n")
    writer.writerow(["Name", "Sequence"])
    for result in dedupe_backbone_results(results):
        writer.writerow([result.primer_name, result.full_primer_sequence])
    return buffer.getvalue().encode("utf-8")
