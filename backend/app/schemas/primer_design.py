from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator

InputSource = Literal["upload", "paste"]
AssemblyMode = Literal["separate", "combined"]
TemplateType = Literal["insert", "backbone"]


class PrimerSettings(BaseModel):
    insert_min_anneal_length: int = 18
    backbone_min_anneal_length: int = 18
    max_anneal_length: int = 30
    target_tm_min: float = 58.0
    target_tm_max: float = 65.0
    max_tm_delta: float = 2.0
    min_gc_percent: float = 40.0
    max_gc_percent: float = 60.0
    homology_length: int = 20


class BackboneInput(BaseModel):
    name: str = Field(min_length=1)
    sequence: str = Field(min_length=1)
    left_boundary: int | None = Field(default=None, ge=0)
    right_boundary: int | None = Field(default=None, ge=0)

    @field_validator("sequence")
    @classmethod
    def normalize_sequence(cls, value: str) -> str:
        return "".join(value.split()).upper()


class InsertRow(BaseModel):
    construct_name: str = Field(min_length=1)
    group_id: str = Field(min_length=1)
    insert_name: str = Field(min_length=1)
    order: int = Field(ge=1)
    sequence: str = Field(min_length=1)
    orientation: Literal["+", "-"] = "+"

    @field_validator("sequence")
    @classmethod
    def normalize_sequence(cls, value: str) -> str:
        return "".join(value.split()).upper()


class PrimerDesignRequest(BaseModel):
    backbone: BackboneInput
    inserts: list[InsertRow]
    settings: PrimerSettings = Field(default_factory=PrimerSettings)


class ImportPreviewRow(BaseModel):
    row_number: int
    construct_name: str
    group_id: str
    insert_name: str
    order: int
    orientation: str
    sequence_length: int


class ImportPreviewResponse(BaseModel):
    preview_rows: list[ImportPreviewRow]
    groups: list[str]
    warnings: list[str]
    rows: list[InsertRow]


class PastePreviewRequest(BaseModel):
    text: str = ""
    assembly_mode: AssemblyMode = "separate"
    construct_name: str = "pasted_construct"
    default_orientation: Literal["+", "-"] = "+"


class PrimerResult(BaseModel):
    construct_name: str
    group_id: str
    insert_name: str
    primer_name: str
    primer_role: Literal["F", "R"]
    template_type: TemplateType
    primer_target: str
    full_primer_sequence: str
    anneal_sequence: str
    homology_arm_sequence: str
    primer_length: int
    anneal_length: int
    homology_length: int
    gc_percent: float
    tm: float
    warnings: list[str]


class PrimerDesignResponse(BaseModel):
    results: list[PrimerResult]
    summary: dict[str, int]
    warnings: list[str]
