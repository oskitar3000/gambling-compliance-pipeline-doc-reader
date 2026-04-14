import io
import json
from typing import Any, Dict

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill


def export_as_json(data: Dict[str, Any]) -> bytes:
    """Serialise extracted data as indented JSON bytes."""
    return json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8")


def export_as_excel(data: Dict[str, Any], doc_type: str) -> bytes:
    """
    Convert extracted data to an Excel workbook and return the raw bytes.

    The workbook has one sheet with two columns — Field and Value — with a
    styled header row matching the application's navy colour scheme.
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = doc_type.replace("_", " ").title()

    # --- Header row ---
    header_fill = PatternFill(start_color="1E3A5F", end_color="1E3A5F", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)

    for col, label in enumerate(["Field", "Value"], start=1):
        cell = ws.cell(row=1, column=col, value=label)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(vertical="center", wrap_text=True)

    ws.row_dimensions[1].height = 22

    # --- Data rows ---
    row_fill_alt = PatternFill(start_color="EBF0F7", end_color="EBF0F7", fill_type="solid")

    for row_idx, (key, value) in enumerate(data.items(), start=2):
        field_label = key.replace("_", " ").title()

        if isinstance(value, list):
            cell_value = "\n".join(f"• {item}" for item in value) if value else "—"
        elif value is None:
            cell_value = "—"
        else:
            cell_value = str(value)

        field_cell = ws.cell(row=row_idx, column=1, value=field_label)
        value_cell = ws.cell(row=row_idx, column=2, value=cell_value)

        for cell in (field_cell, value_cell):
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            if row_idx % 2 == 0:
                cell.fill = row_fill_alt

        field_cell.font = Font(bold=True)

        # Adjust row height for multi-line list values
        if isinstance(value, list) and len(value) > 1:
            ws.row_dimensions[row_idx].height = max(15, 15 * len(value))

    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 55

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.read()
