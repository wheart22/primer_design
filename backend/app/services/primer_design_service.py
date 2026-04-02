from __future__ import annotations

from collections import defaultdict

from app.domain.assembly_planner import build_insert_plans
from app.domain.primer_rules import choose_anneal_candidate
from app.domain.sequence_utils import reverse_complement, sanitize_sequence
from app.schemas.primer_design import (
    BackboneInput,
    InsertRow,
    PrimerDesignRequest,
    PrimerDesignResponse,
    PrimerResult,
)


def validate_backbone(backbone: BackboneInput, homology_length: int) -> list[str]:
    warnings: list[str] = []
    sanitized = sanitize_sequence(backbone.sequence)
    if len(sanitized) < homology_length:
        warnings.append("backbone 长度不足，同源臂将自动截短")
    return warnings


def _build_primer_name(backbone_name: str, primer_target: str, role: str, order: int | None = None) -> str:
    if primer_target == "backbone" or order is None:
        return f"{backbone_name}_{primer_target}_{role}"
    return f"{backbone_name}_{primer_target}_{order}_{role}"


def _choose_backbone_candidate(sequence: str, request: PrimerDesignRequest) -> tuple[str, float, float, list[str]]:
    candidate = choose_anneal_candidate(
        sequence,
        request.settings,
        reverse=False,
        min_length=request.settings.backbone_min_anneal_length,
    )
    return candidate.anneal_sequence, candidate.tm, candidate.gc_percent, candidate.warnings


def _choose_insert_candidate(sequence: str, request: PrimerDesignRequest) -> tuple[str, float, float, list[str]]:
    candidate = choose_anneal_candidate(
        sequence,
        request.settings,
        reverse=False,
        min_length=request.settings.insert_min_anneal_length,
    )
    return candidate.anneal_sequence, candidate.tm, candidate.gc_percent, candidate.warnings


def _build_result(
    construct_name: str,
    group_id: str,
    insert_name: str,
    role: str,
    homology_arm_sequence: str,
    anneal_sequence: str,
    tm: float,
    gc: float,
    warnings: list[str],
    backbone_name: str,
    template_type: str,
    primer_target: str,
    order: int | None = None,
) -> PrimerResult:
    full_primer_sequence = homology_arm_sequence + anneal_sequence
    return PrimerResult(
        construct_name=construct_name,
        group_id=group_id,
        insert_name=insert_name,
        primer_name=_build_primer_name(backbone_name, primer_target, role, order=order),
        primer_role=role,
        template_type=template_type,
        primer_target=primer_target,
        full_primer_sequence=full_primer_sequence,
        anneal_sequence=anneal_sequence,
        homology_arm_sequence=homology_arm_sequence,
        primer_length=len(full_primer_sequence),
        anneal_length=len(anneal_sequence),
        homology_length=len(homology_arm_sequence),
        gc_percent=gc,
        tm=tm,
        warnings=warnings,
    )


def _validate_group_rows(rows: list[InsertRow]) -> list[str]:
    warnings: list[str] = []
    orders = sorted(row.order for row in rows)
    if len(orders) != len(set(orders)):
        raise ValueError("同一 group_id 下存在重复 order")
    expected_orders = list(range(1, len(orders) + 1))
    if orders != expected_orders:
        warnings.append("group 内 order 不连续，已按 order 排序处理")
    return warnings


def _build_backbone_primers(
    request: PrimerDesignRequest,
    construct_name: str,
    group_id: str,
    rows: list[InsertRow],
) -> list[PrimerResult]:
    backbone_sequence = sanitize_sequence(request.backbone.sequence)
    backbone_name = request.backbone.name
    forward_anneal, forward_tm, forward_gc, forward_warnings = _choose_backbone_candidate(
        reverse_complement(backbone_sequence), request
    )
    reverse_anneal, reverse_tm, reverse_gc, reverse_warnings = _choose_backbone_candidate(backbone_sequence, request)
    shared_warnings = list(dict.fromkeys(forward_warnings + reverse_warnings))
    if abs(forward_tm - reverse_tm) > request.settings.max_tm_delta:
        shared_warnings.append("引物对 Tm 差值超过阈值")

    return [
        _build_result(
            construct_name=construct_name,
            group_id=group_id,
            insert_name="backbone",
            role="F",
            homology_arm_sequence="",
            anneal_sequence=forward_anneal,
            tm=forward_tm,
            gc=forward_gc,
            warnings=shared_warnings,
            backbone_name=backbone_name,
            template_type="backbone",
            primer_target="backbone",
        ),
        _build_result(
            construct_name=construct_name,
            group_id=group_id,
            insert_name="backbone",
            role="R",
            homology_arm_sequence="",
            anneal_sequence=reverse_anneal,
            tm=reverse_tm,
            gc=reverse_gc,
            warnings=shared_warnings,
            backbone_name=backbone_name,
            template_type="backbone",
            primer_target="backbone",
        ),
    ]


def dedupe_backbone_results(results: list[PrimerResult]) -> list[PrimerResult]:
    deduped: list[PrimerResult] = []
    seen_backbone_keys: set[tuple[str, str, str, str, str]] = set()

    for result in results:
        if result.template_type != "backbone":
            deduped.append(result)
            continue

        key = (
            result.template_type,
            result.primer_name,
            result.full_primer_sequence,
            result.anneal_sequence,
            result.homology_arm_sequence,
        )
        if key in seen_backbone_keys:
            continue
        seen_backbone_keys.add(key)
        deduped.append(result)

    return deduped


def design_primers(request: PrimerDesignRequest) -> PrimerDesignResponse:
    global_warnings = validate_backbone(request.backbone, request.settings.homology_length)
    grouped_rows: dict[tuple[str, str], list[InsertRow]] = defaultdict(list)

    for row in request.inserts:
        grouped_rows[(row.construct_name, row.group_id)].append(row)

    results: list[PrimerResult] = []

    for (construct_name, group_id), rows in grouped_rows.items():
        group_warnings = _validate_group_rows(rows)
        plans = build_insert_plans(request.backbone, rows, request.settings.homology_length)

        for plan in plans:
            sequence = sanitize_sequence(plan.oriented_sequence)
            forward_anneal, forward_tm, forward_gc, forward_warnings = _choose_insert_candidate(sequence, request)
            reverse_anneal, reverse_tm, reverse_gc, reverse_warnings = _choose_insert_candidate(
                reverse_complement(sequence), request
            )

            pair_warnings = list(dict.fromkeys(group_warnings + forward_warnings + reverse_warnings))
            if abs(forward_tm - reverse_tm) > request.settings.max_tm_delta:
                pair_warnings.append("引物对 Tm 差值超过阈值")

            results.append(
                _build_result(
                    construct_name=construct_name,
                    group_id=group_id,
                    insert_name=plan.insert_name,
                    role="F",
                    homology_arm_sequence=plan.forward_homology,
                    anneal_sequence=forward_anneal,
                    tm=forward_tm,
                    gc=forward_gc,
                    warnings=pair_warnings,
                    backbone_name=request.backbone.name,
                    template_type="insert",
                    primer_target=plan.insert_name,
                    order=plan.order,
                )
            )
            results.append(
                _build_result(
                    construct_name=construct_name,
                    group_id=group_id,
                    insert_name=plan.insert_name,
                    role="R",
                    homology_arm_sequence=plan.reverse_homology,
                    anneal_sequence=reverse_anneal,
                    tm=reverse_tm,
                    gc=reverse_gc,
                    warnings=pair_warnings,
                    backbone_name=request.backbone.name,
                    template_type="insert",
                    primer_target=plan.insert_name,
                    order=plan.order,
                )
            )

        results.extend(_build_backbone_primers(request, construct_name, group_id, rows))

    summary = {
        "construct_count": len(grouped_rows),
        "insert_count": len(request.inserts),
        "primer_count": len(results),
    }
    return PrimerDesignResponse(results=results, summary=summary, warnings=global_warnings)
