"""Экспорт результатов в Excel (графы 1–20)."""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

from database import TABLE_HEADERS, fetch_all


def export_to_excel(output_path: Path) -> int:
    rows = fetch_all()
    wb = Workbook()
    ws = wb.active
    ws.title = "Результаты теста"

    header_font = Font(bold=True)
    for col, title in enumerate(TABLE_HEADERS, start=1):
        cell = ws.cell(row=1, column=col, value=title)
        cell.font = header_font
        cell.alignment = Alignment(wrap_text=True, vertical="top")

    for r_idx, row in enumerate(rows, start=2):
        col = 1
        ws.cell(row=r_idx, column=col, value=row["id"])
        col += 1
        ws.cell(row=r_idx, column=col, value=row["full_name"])
        col += 1
        for i in range(1, 13):
            ws.cell(row=r_idx, column=col, value=row[f"block{i}"])
            col += 1
        ws.cell(row=r_idx, column=col, value=row["total"])
        col += 1
        ws.cell(row=r_idx, column=col, value=row["burnout_symptoms_summary"])
        col += 1
        ws.cell(row=r_idx, column=col, value=row["burnout_symptoms_blocks"])
        col += 1
        ws.cell(row=r_idx, column=col, value=row["general_index"] or "—")
        col += 1
        ws.cell(row=r_idx, column=col, value=row["participant_message"])
        col += 1
        ws.cell(row=r_idx, column=col, value=row["export_signs"])

    for column_cells in ws.columns:
        max_len = 12
        letter = column_cells[0].column_letter
        for cell in column_cells:
            if cell.value:
                max_len = max(max_len, min(len(str(cell.value)) + 2, 60))
        ws.column_dimensions[letter].width = max_len

    wb.save(output_path)
    return len(rows)
