"""Format reviewed shortlist data locally. No network or outreach."""
import argparse
import json
import re
from pathlib import Path


def export(data, dest, *, outcomes=False, private_contacts=False):
    import yaml
    from openpyxl import Workbook, load_workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    cfg = yaml.safe_load((Path(__file__).resolve().parents[1] / "skill.yaml").read_text(encoding="utf-8"))["workflow"]
    tables = dict(cfg["workbook"])
    optional = cfg["optional_workbook"]
    if not isinstance(data, dict) or set(data) - (tables.keys() | optional.keys()):
        raise ValueError("Expected JSON keyed by configured sheet names")
    if outcomes:
        tables["毕业去向"] = optional["毕业去向"]
    if private_contacts:
        tables["潜在联系人"] = optional["潜在联系人"]
    book = Workbook()
    book.remove(book.active)
    for title, cols in tables.items():
        sheet = book.create_sheet(title)
        sheet.freeze_panes = "B2"
        sheet.sheet_view.showGridLines = False
        sheet.append(cols)
        sheet.row_dimensions[1].height = 28
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="174961")
            sheet.column_dimensions[get_column_letter(cell.column)].width = (
                14 if cell.column == 1 else 40 if cell.value in ("官网原文", "英文草稿", "建议问题", "LinkedIn URL") else 25)
        records = data.get(title, [])
        if not isinstance(records, list):
            raise ValueError("Expected an array of rows")
        for i, row in enumerate(records, 2):
            if not isinstance(row, dict) or set(row) - set(cols) or not row.get("编号"):
                raise ValueError(f"Check columns and ID in {title} row {i}")
            for j, field in enumerate(cols, 1):
                raw = row.get(field)
                value = "" if raw is None else str(raw)
                if len(value) > 32767:
                    raise ValueError("Split long text before export")
                if title != "潜在联系人" and re.search(r"linkedin\.com/(?:in|pub)/", value, re.I):
                    raise ValueError("Personal LinkedIn URL outside private sheet")
                cell = sheet.cell(i, j, value)
                cell.data_type = "s"
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                if i % 2 == 0:
                    cell.fill = PatternFill("solid", fgColor="E9F5F4")
                if field == "LinkedIn URL" and value and value != "未知":
                    if not re.fullmatch(r"https://(?:www\.)?linkedin\.com/in/[\w%.-]+/?", value):
                        raise ValueError("Expected a LinkedIn profile URL without query parameters")
                    cell.hyperlink = value
                    cell.font = Font(color="005A96", underline="single")
            sheet.row_dimensions[i].height = 90
        sheet.auto_filter.ref = sheet.dimensions
    with Path(dest).open("xb") as f:
        book.save(f)
    check = load_workbook(dest)
    try:
        if check.sheetnames != list(tables) or any(
                s.max_row != 1 + len(data.get(s.title, [])) for s in check):
            raise ValueError("Workbook verification failed")
    finally:
        check.close()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path, help="JSON object with arrays keyed by sheet name")
    cli.add_argument("output", type=Path, help="New .xlsx path")
    cli.add_argument("--outcomes", action="store_true", help="Include anonymized outcomes")
    cli.add_argument("--private-contacts", action="store_true", help="Include private contact records")
    args = cli.parse_args()
    export(json.loads(args.input.read_text(encoding="utf-8-sig")), args.output,
           outcomes=args.outcomes, private_contacts=args.private_contacts)
