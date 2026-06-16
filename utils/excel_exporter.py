import os
from datetime import datetime
from typing import List
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from models.data_models import AuthRecord


class ExcelExporter:
    HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    HEADER_FONT = Font(name="Microsoft YaHei", bold=True, color="FFFFFF", size=10)
    CELL_FONT = Font(name="Microsoft YaHei", size=10)
    BORDER = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    HEADERS = [
        ("CPU ID", 20),
        ("设备型号", 15),
        ("授权状态", 12),
        ("授权时间", 20),
        ("KEY", 25),
        ("可用授权数", 12),
    ]

    @classmethod
    def export(cls, records: List[AuthRecord], filepath: str = None) -> str:
        if filepath is None:
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = os.path.join(desktop, f"授权记录_{ts}.xlsx")

        wb = Workbook()
        ws = wb.active
        ws.title = "授权记录"

        col = 1
        for header_text, width in cls.HEADERS:
            cell = ws.cell(row=1, column=col, value=header_text)
            cell.font = cls.HEADER_FONT
            cell.fill = cls.HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = cls.BORDER
            ws.column_dimensions[cell.column_letter].width = width
            col += 1

        for row_idx, record in enumerate(records, start=2):
            values = [
                record.cpu_id,
                record.device_model,
                record.auth_status,
                record.auth_time,
                record.key,
                record.available_count,
            ]
            for col_idx, val in enumerate(values, start=1):
                cell = ws.cell(row=row_idx, column=col_idx, value=val)
                cell.font = cls.CELL_FONT
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.border = cls.BORDER

        ws.auto_filter.ref = ws.dimensions
        wb.save(filepath)
        return filepath
