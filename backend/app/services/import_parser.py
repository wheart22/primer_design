from __future__ import annotations

import csv
import re
from io import BytesIO, StringIO
from pathlib import Path

from openpyxl import load_workbook

from app.domain.sequence_utils import sanitize_sequence
from app.schemas.primer_design import AssemblyMode, ImportPreviewResponse, ImportPreviewRow, InsertRow

REQUIRED_COLUMNS = [
    "construct_name",
    "group_id",
    "insert_name",
    "order",
    "sequence",
    "orientation",
]
COLUMN_ALIASES = {
    "name": "insert_name",
    "insert_name": "insert_name",
    "sequence": "sequence",
    "seq": "sequence",
    "orientation": "orientation",
    "dir": "orientation",
    "direction": "orientation",
}
OPTIONAL_COLUMNS = {"insert_name", "orientation"}
MINIMAL_COLUMNS = {"sequence"}
DEFAULT_CONSTRUCT_NAME = "uploaded_construct"
DEFAULT_GROUP_ID = "G1"
DEFAULT_ORIENTATION = "+"
HEADER_NAMES = {"name", "insert_name"}
HEADER_SEQUENCES = {"sequence", "seq"}
HEADER_ORIENTATIONS = {"orientation", "dir", "direction"}


def _normalize_columns(row: dict[str, object]) -> dict[str, str]:
    normalized: dict[str, str] = {}
    for key, value in row.items():
        raw_key = str(key).strip()
        normalized_key = COLUMN_ALIASES.get(raw_key, raw_key)
        normalized[normalized_key] = "" if value is None else str(value).strip()
    return normalized


def _read_csv_rows(content: bytes) -> list[dict[str, str]]:
    text = content.decode("utf-8-sig")
    reader = csv.DictReader(StringIO(text))
    return [_normalize_columns(row) for row in reader if row]


def _read_excel_rows(content: bytes) -> list[dict[str, str]]:
    workbook = load_workbook(filename=BytesIO(content), read_only=True, data_only=True)
    sheet = workbook.active
    rows = list(sheet.iter_rows(values_only=True))
    if not rows:
        return []
    headers = ["" if value is None else COLUMN_ALIASES.get(str(value).strip(), str(value).strip()) for value in rows[0]]
    records: list[dict[str, str]] = []
    for raw_row in rows[1:]:
        if raw_row is None or not any(value is not None and str(value).strip() for value in raw_row):
            continue
        row = {headers[index]: raw_row[index] if index < len(raw_row) else "" for index in range(len(headers))}
        records.append(_normalize_columns(row))
    return records


def _read_rows(filename: str, content: bytes) -> list[dict[str, str]]:
    suffix = Path(filename).suffix.lower()
    if suffix == ".csv":
        return _read_csv_rows(content)
    if suffix in {".xlsx", ".xls"}:
        return _read_excel_rows(content)
    raise ValueError("仅支持 CSV 或 Excel 文件")


def _normalize_orientation(value: str, default_orientation: str = DEFAULT_ORIENTATION) -> str:
    normalized = value.strip().lower() if value else ""
    if not normalized:
        return default_orientation
    if normalized in {"+", "plus", "forward", "5to3", "5'to3'", "5’-3’", "5'-3'", "5→3", "5’-to-3’"}:
        return "+"
    if normalized in {"-", "minus", "reverse", "3to5", "3'to5'", "3’-5’", "3'-5'", "3→5", "3’-to-5’"}:
        return "-"
    raise ValueError(f"orientation 不合法: {value}")


def _build_insert_row(
    sequence: str,
    index: int,
    assembly_mode: AssemblyMode,
    construct_name: str,
    insert_name: str | None = None,
    orientation: str = DEFAULT_ORIENTATION,
) -> InsertRow:
    if assembly_mode == "separate":
        group_id = f"G{index}"
        order = 1
    else:
        group_id = DEFAULT_GROUP_ID
        order = index

    return InsertRow(
        construct_name=construct_name,
        group_id=group_id,
        insert_name=insert_name or f"insert_{index}",
        order=order,
        sequence=sanitize_sequence(sequence),
        orientation=_normalize_orientation(orientation),
    )


def _parse_full_records(records: list[dict[str, str]]) -> list[InsertRow]:
    rows: list[InsertRow] = []
    for row in records:
        rows.append(
            InsertRow(
                construct_name=row["construct_name"],
                group_id=row["group_id"],
                insert_name=row["insert_name"],
                order=int(row["order"]),
                sequence=sanitize_sequence(row["sequence"]),
                orientation=_normalize_orientation(row.get("orientation", DEFAULT_ORIENTATION)),
            )
        )
    return rows


def _parse_minimal_records(
    records: list[dict[str, str]],
    assembly_mode: AssemblyMode,
    construct_name: str = DEFAULT_CONSTRUCT_NAME,
) -> list[InsertRow]:
    rows: list[InsertRow] = []
    for index, row in enumerate(records, start=1):
        rows.append(
            _build_insert_row(
                sequence=row.get("sequence", ""),
                index=index,
                assembly_mode=assembly_mode,
                construct_name=construct_name,
                insert_name=row.get("insert_name") or None,
                orientation=row.get("orientation", DEFAULT_ORIENTATION),
            )
        )
    return rows


def _resolve_records(records: list[dict[str, str]], assembly_mode: AssemblyMode) -> list[InsertRow]:
    columns = {column for column in records[0] if column}
    if set(REQUIRED_COLUMNS).issubset(columns):
        return _parse_full_records(records)
    if MINIMAL_COLUMNS.issubset(columns) and columns.issubset(MINIMAL_COLUMNS | OPTIONAL_COLUMNS):
        return _parse_minimal_records(records, assembly_mode=assembly_mode)
    raise ValueError("导入格式不支持：请提供 sequence 列，或使用完整模板")


def parse_import_file(filename: str, content: bytes, assembly_mode: AssemblyMode = "separate") -> list[InsertRow]:
    records = _read_rows(filename, content)
    if not records:
        return []
    return _resolve_records(records, assembly_mode=assembly_mode)


def _looks_like_header(parts: list[str]) -> bool:
    normalized = [part.strip().lower() for part in parts]
    if len(normalized) >= 2 and normalized[0] in HEADER_NAMES and normalized[1] in HEADER_SEQUENCES:
        return True
    return False


def _split_pasted_line(raw_line: str) -> tuple[str | None, str, str | None]:
    line = raw_line.strip()
    if not line:
        return None, "", None

    if "\t" in line:
        parts = [part.strip() for part in line.split("\t") if part.strip()]
    else:
        parts = [part.strip() for part in re.split(r"\s*,\s*", line) if part.strip()]

    if not parts:
        return None, "", None
    if _looks_like_header(parts):
        return None, "", None
    if len(parts) >= 3 and parts[2].strip().lower() in HEADER_ORIENTATIONS:
        return None, "", None
    if len(parts) >= 3:
        orientation = parts[2] if parts[2].strip().lower() in {"+", "-", "plus", "minus", "forward", "reverse", "5to3", "3to5", "5'to3'", "3'to5'", "5’-3’", "3’-5’", "5'-3'", "3'-5'", "5→3", "3→5", "5’-to-3’", "3’-to-5’"} else None
        return parts[0], parts[1], orientation
    if len(parts) >= 2:
        return parts[0], parts[1], None
    return None, line, None



def parse_pasted_text(
    text: str,
    assembly_mode: AssemblyMode,
    construct_name: str = "pasted_construct",
    default_orientation: str = DEFAULT_ORIENTATION,
) -> list[InsertRow]:
    rows: list[InsertRow] = []
    for raw_line in text.splitlines():
        insert_name, sequence, orientation = _split_pasted_line(raw_line)
        if not sequence:
            continue
        rows.append(
            _build_insert_row(
                sequence=sequence,
                index=len(rows) + 1,
                assembly_mode=assembly_mode,
                construct_name=construct_name,
                insert_name=insert_name,
                orientation=orientation or default_orientation,
            )
        )
    return rows


def build_preview(rows: list[InsertRow]) -> ImportPreviewResponse:
    warnings: list[str] = []
    preview_rows: list[ImportPreviewRow] = []
    groups: dict[str, set[int]] = {}

    for index, row in enumerate(rows, start=1):
        groups.setdefault(row.group_id, set())
        if row.order in groups[row.group_id]:
            warnings.append(f"group_id={row.group_id} 存在重复 order={row.order}")
        groups[row.group_id].add(row.order)
        preview_rows.append(
            ImportPreviewRow(
                row_number=index,
                construct_name=row.construct_name,
                group_id=row.group_id,
                insert_name=row.insert_name,
                order=row.order,
                orientation=row.orientation,
                sequence_length=len(row.sequence),
            )
        )

    return ImportPreviewResponse(
        preview_rows=preview_rows,
        groups=sorted(groups.keys()),
        warnings=warnings,
        rows=rows,
    )
