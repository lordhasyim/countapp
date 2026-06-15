"""CSV and Excel export of count history records."""

import csv
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Font

COLUMNS = ["No", "Tanggal", "Foto", "Jumlah Filter"]


def export_to_csv(records: list[dict[str, Any]], output_path: str) -> bool:
    """Export count history records to a CSV file.

    Args:
        records: List of record dictionaries with keys "created_at", "photo_path" and "result".
        output_path: Path to the output CSV file.

    Returns:
        True if the export succeeded, False otherwise.
    """
    try:
        with open(output_path, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(COLUMNS)
            for index, record in enumerate(records, start=1):
                writer.writerow([
                    index,
                    record["created_at"],
                    record["photo_path"],
                    record["result"],
                ])
        return True
    except OSError:
        return False


def export_to_excel(records: list[dict[str, Any]], output_path: str) -> bool:
    """Export count history records to an Excel file with basic formatting.

    Args:
        records: List of record dictionaries with keys "created_at", "photo_path" and "result".
        output_path: Path to the output XLSX file.

    Returns:
        True if the export succeeded, False otherwise.
    """
    try:
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Riwayat"

        sheet.append(COLUMNS)
        for cell in sheet[1]:
            cell.font = Font(bold=True)

        for index, record in enumerate(records, start=1):
            sheet.append([
                index,
                record["created_at"],
                record["photo_path"],
                record["result"],
            ])

        for column_cells in sheet.columns:
            max_length = max(len(str(cell.value)) for cell in column_cells if cell.value is not None)
            column_letter = column_cells[0].column_letter
            sheet.column_dimensions[column_letter].width = max_length + 2

        workbook.save(output_path)
        return True
    except OSError:
        return False
