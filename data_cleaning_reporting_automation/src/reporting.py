from __future__ import annotations

from io import BytesIO
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def build_excel_report(
    original: pd.DataFrame,
    cleaned: pd.DataFrame,
    cleaning_log: dict,
    before_profile: pd.DataFrame,
    after_profile: pd.DataFrame,
) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        cleaned.to_excel(writer, sheet_name="Cleaned Data", index=False)
        pd.DataFrame([cleaning_log]).to_excel(writer, sheet_name="Cleaning Summary", index=False)
        before_profile.to_excel(writer, sheet_name="Quality Before", index=False)
        after_profile.to_excel(writer, sheet_name="Quality After", index=False)
        original.head(1000).to_excel(writer, sheet_name="Original Sample", index=False)
    output.seek(0)
    return output.getvalue()


def build_pdf_report(
    source_name: str,
    cleaning_log: dict,
    before_profile: pd.DataFrame,
    after_profile: pd.DataFrame,
) -> bytes:
    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("Data Cleaning & Reporting Summary", styles["Title"]),
        Spacer(1, 8),
        Paragraph(f"Source file: {escape(str(source_name))}", styles["Normal"]),
        Paragraph("Generated automatically by the Data Cleaning & Reporting Automation app.", styles["Normal"]),
        Spacer(1, 12),
        Paragraph("Cleaning metrics", styles["Heading2"]),
    ]
    rows = [["Metric", "Value"]]
    for key, value in cleaning_log.items():
        rows.append([str(key).replace("_", " ").title(), str(value)])
    table = Table(rows, colWidths=[250, 230], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.extend([table, Spacer(1, 14), Paragraph("Column quality comparison", styles["Heading2"])])
    compare = [["Column", "Missing before", "Missing after"]]
    before_map = dict(zip(before_profile["column"], before_profile["missing_count"]))
    after_map = dict(zip(after_profile["column"], after_profile["missing_count"]))
    for column in before_profile["column"]:
        compare.append([str(column), str(before_map.get(column, 0)), str(after_map.get(column, 0))])
    quality_table = Table(compare, colWidths=[260, 110, 110], repeatRows=1)
    quality_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(quality_table)
    doc.build(story)
    output.seek(0)
    return output.getvalue()
