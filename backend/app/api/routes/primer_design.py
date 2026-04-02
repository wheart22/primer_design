from __future__ import annotations

from fastapi import APIRouter, Body, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from app.schemas.primer_design import ImportPreviewResponse, PastePreviewRequest, PrimerDesignRequest, PrimerDesignResponse
from app.services.export_service import export_results_to_excel, export_results_to_snapgene_tsv
from app.services.import_parser import build_preview, parse_import_file, parse_pasted_text
from app.services.primer_design_service import design_primers

router = APIRouter(tags=["primer-design"])


@router.post("/import-preview", response_model=ImportPreviewResponse)
async def import_preview(
    file: UploadFile = File(...),
    assembly_mode: str = Form("separate"),
) -> ImportPreviewResponse:
    try:
        content = await file.read()
        rows = parse_import_file(file.filename or "upload.csv", content, assembly_mode=assembly_mode)
        return build_preview(rows)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/paste-preview", response_model=ImportPreviewResponse)
def paste_preview(request: PastePreviewRequest = Body(...)) -> ImportPreviewResponse:
    try:
        rows = parse_pasted_text(
            text=request.text,
            assembly_mode=request.assembly_mode,
            construct_name=request.construct_name,
            default_orientation=request.default_orientation,
        )
        return build_preview(rows)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/design", response_model=PrimerDesignResponse)
def create_primer_design(request: PrimerDesignRequest) -> PrimerDesignResponse:
    try:
        return design_primers(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/export")
def export_primer_results(request: PrimerDesignRequest) -> StreamingResponse:
    try:
        response = design_primers(request)
        content = export_results_to_excel(response.results)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return StreamingResponse(
        iter([content]),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="primer_results.xlsx"'},
    )


@router.post("/export-snapgene")
def export_primer_results_for_snapgene(request: PrimerDesignRequest) -> StreamingResponse:
    try:
        response = design_primers(request)
        content = export_results_to_snapgene_tsv(response.results)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return StreamingResponse(
        iter([content]),
        media_type="text/tab-separated-values; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="primer_results_snapgene.tsv"'},
    )
