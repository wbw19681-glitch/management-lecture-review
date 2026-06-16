#!/usr/bin/env python3
"""Create or append management lecture review tables to a DOCX file.

Input JSON schema:
{
  "course": "SMO308",
  "lecture": "Lecture 1",
  "questions": [
    {
      "question_en": "...",
      "question_zh": "...",
      "paragraphs": [
        {
          "english": "...",
          "chinese": "...",
          "logic_chain": "..."
        }
      ]
    }
  ]
}
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import pathlib
import shutil

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_width(cell, width_dxa: int) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(width_dxa))
    tc_w.set(qn("w:type"), "dxa")


def set_table_borders(table) -> None:
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.find(qn("w:tblBorders"))
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for name in ("top", "left", "bottom", "right", "insideH", "insideV"):
        elem = borders.find(qn(f"w:{name}"))
        if elem is None:
            elem = OxmlElement(f"w:{name}")
            borders.append(elem)
        elem.set(qn("w:val"), "single")
        elem.set(qn("w:sz"), "6")
        elem.set(qn("w:space"), "0")
        elem.set(qn("w:color"), "C9D3DF")


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_run_style(run, bold=False, size=9.5, color="1F2937") -> None:
    run.bold = bold
    run.font.name = "Arial"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)


def add_text(paragraph, text: str, bold=False, size=9.5, color="1F2937") -> None:
    run = paragraph.add_run(text)
    set_run_style(run, bold=bold, size=size, color=color)


def configure_landscape(doc: Document) -> None:
    section = doc.sections[-1]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width = Inches(11)
    section.page_height = Inches(8.5)
    section.top_margin = Inches(0.55)
    section.bottom_margin = Inches(0.55)
    section.left_margin = Inches(0.55)
    section.right_margin = Inches(0.55)


def add_heading(doc: Document, text: str, level: int) -> None:
    paragraph = doc.add_paragraph()
    style = f"Heading {level}" if level else None
    if style:
        paragraph.style = style
    add_text(paragraph, text, bold=True, size=15 if level == 1 else 12.5, color="17324D")
    paragraph.paragraph_format.space_before = Pt(8)
    paragraph.paragraph_format.space_after = Pt(5)


def make_table(doc: Document, question: dict) -> None:
    add_heading(doc, question["question_en"], 2)
    zh = question.get("question_zh", "").strip()
    if zh:
        p = doc.add_paragraph()
        add_text(p, f"中文：{zh}", bold=True, size=10, color="475569")
        p.paragraph_format.space_after = Pt(5)

    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)

    left_width = 6500
    right_width = 7940
    headers = table.rows[0].cells
    headers[0].text = ""
    headers[1].text = ""
    for cell, text in zip(headers, ("Bilingual Answer by Paragraph", "English Keyword Logic Chain")):
        set_cell_shading(cell, "D9EAF7")
        set_cell_width(cell, left_width if cell is headers[0] else right_width)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_text(p, text, bold=True, size=9.5, color="17324D")
    set_repeat_table_header(table.rows[0])

    for idx, para in enumerate(question.get("paragraphs", []), start=1):
        row = table.add_row()
        left, right = row.cells
        set_cell_width(left, left_width)
        set_cell_width(right, right_width)
        left.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
        right.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP

        lp = left.paragraphs[0]
        add_text(lp, f"Paragraph {idx}\n", bold=True, size=9.4, color="17324D")
        add_text(lp, "English: ", bold=True, size=9.2, color="334155")
        add_text(lp, para.get("english", "").strip(), size=9.2)
        add_text(lp, "\n中文：", bold=True, size=9.2, color="334155")
        add_text(lp, para.get("chinese", "").strip(), size=9.2)

        rp = right.paragraphs[0]
        add_text(rp, para.get("logic_chain", "").strip(), size=8.8)

    doc.add_paragraph()


def append_payload(doc: Document, payload: dict) -> None:
    configure_landscape(doc)
    add_heading(doc, payload.get("lecture", "Lecture Review"), 1)
    for question in payload.get("questions", []):
        make_table(doc, question)


def create_template(path: pathlib.Path) -> None:
    sample = {
        "course": "Course",
        "lecture": "Lecture X",
        "questions": [
            {
                "question_en": "Q1. Sample learning objective question",
                "question_zh": "示例学习目标问题",
                "paragraphs": [
                    {
                        "english": "This cell keeps the complete English paragraph first.",
                        "chinese": "这一栏在英文之后保留完整中文段落。",
                        "logic_chain": "Complete English point → matching keyword logic chain → no information point deleted",
                    }
                ],
            }
        ],
    }
    doc = Document()
    append_payload(doc, sample)
    doc.save(path)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("json_input", type=pathlib.Path, nargs="?")
    parser.add_argument("-o", "--output", type=pathlib.Path)
    parser.add_argument("--append-to", type=pathlib.Path)
    parser.add_argument("--no-backup", action="store_true")
    parser.add_argument("--make-template", type=pathlib.Path)
    args = parser.parse_args()

    if args.make_template:
        create_template(args.make_template)
        return 0

    if not args.json_input:
        raise SystemExit("Provide JSON input or --make-template.")
    payload = json.loads(args.json_input.read_text(encoding="utf-8"))

    if args.append_to:
        target = args.append_to
        if target.exists():
            if not args.no_backup:
                stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
                backup = target.with_name(f"{target.stem}_backup_{stamp}{target.suffix}")
                shutil.copy2(target, backup)
            doc = Document(target)
        else:
            doc = Document()
        append_payload(doc, payload)
        doc.save(target)
    else:
        if not args.output:
            course = payload.get("course", "course")
            args.output = pathlib.Path(f"{course}复习文档.docx")
        doc = Document()
        append_payload(doc, payload)
        doc.save(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
