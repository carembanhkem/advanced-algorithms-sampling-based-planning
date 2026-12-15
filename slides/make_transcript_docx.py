"""Build Transcript.docx from Transcript.md (written by animate.py).

Keeps the speaker/time table, the recording instructions, the (CLICK) and (DEMO) cues
(highlighted) and the demo boxes, so the Word file can be printed and read while recording.
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).parent
NAVY = RGBColor(0x0B, 0x3C, 0x49)
CUE = RGBColor(0xC8, 0x55, 0x3D)


def runs(p, text, size=None, color=None):
    """Write text with **bold**, `code`, (CLICK) and (DEMO) formatting."""
    for tok in re.split(r"(\*\*[^*]+\*\*|`[^`]+`|\(CLICK\)|\(DEMO\))", text):
        if not tok:
            continue
        if tok.startswith("**"):
            r = p.add_run(tok[2:-2]); r.bold = True
        elif tok.startswith("`"):
            r = p.add_run(tok[1:-1]); r.font.name = "Consolas"
        elif tok in ("(CLICK)", "(DEMO)"):
            r = p.add_run(tok); r.bold = True; r.font.color.rgb = CUE
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        else:
            r = p.add_run(tok)
        if size:
            r.font.size = Pt(size)
        if color is not None and not tok.startswith("("):
            r.font.color.rgb = color


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), hex_fill)
    tcPr.append(sh)


def main():
    lines = (HERE / "Transcript.md").read_text(encoding="utf-8").splitlines()
    doc = Document()
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2.2)
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(12)
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("|"):                                  # table
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.match(r"^\|[-| ]+\|$", lines[i]):
                    rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                i += 1
            tb = doc.add_table(rows=len(rows), cols=len(rows[0]))
            tb.style = "Table Grid"
            for ri, row in enumerate(rows):
                for ci, val in enumerate(row):
                    c = tb.cell(ri, ci); c.text = ""
                    runs(c.paragraphs[0], val, size=10)
                    if ri == 0:
                        for r in c.paragraphs[0].runs: r.bold = True
                        shade(c, "D9E6EA")
                    elif row[2] == "Hong":
                        shade(c, "FBEFE0")
            doc.add_paragraph()
            continue
        if ln.startswith("```"):                                 # code block
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                p = doc.add_paragraph(); r = p.add_run(lines[i].strip()); r.font.name = "Consolas"; r.font.size = Pt(10)
                p.paragraph_format.left_indent = Cm(1); p.paragraph_format.space_after = Pt(0)
                i += 1
            i += 1
            continue
        if ln.startswith(">"):                                   # demo box
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i][1:].strip()); i += 1
            tb = doc.add_table(rows=1, cols=1); tb.style = "Table Grid"
            c = tb.cell(0, 0); shade(c, "FFF4CC"); c.text = ""
            first = True
            for b in buf:
                if b.startswith("```") or not b:
                    continue
                p = c.paragraphs[0] if first else c.add_paragraph()
                first = False
                if b.startswith(("python", "docker", "cd ")):
                    r = p.add_run(b); r.font.name = "Consolas"; r.font.size = Pt(10.5)
                else:
                    runs(p, b, size=11)
            doc.add_paragraph()
            continue
        if ln.startswith("# ") and i == 0:
            doc.add_heading(ln[2:], 0)
        elif ln.startswith("# "):
            h = doc.add_heading(ln[2:], 1)
            h.paragraph_format.page_break_before = True
        elif ln.startswith("## "):
            h = doc.add_heading(ln[3:], 2)
            for r in h.runs: r.font.color.rgb = NAVY
        elif re.match(r"^\d+\. ", ln):
            txt = ln.split(". ", 1)[1]
            while i + 1 < len(lines) and lines[i + 1].startswith("   ") and not lines[i + 1].strip().startswith("```"):
                i += 1
                txt = txt.rstrip() + " " + lines[i].strip()
            p = doc.add_paragraph(style="List Number"); runs(p, txt)
        elif ln.strip():
            # join hard-wrapped lines of one paragraph
            while (i + 1 < len(lines) and lines[i + 1].strip() and not lines[i + 1].startswith(("#", "|", ">", "```"))
                   and not re.match(r"^\d+\. ", lines[i + 1]) and not lines[i + 1].startswith("   ")):
                i += 1
                ln = ln.rstrip() + " " + lines[i].strip()
            p = doc.add_paragraph(); runs(p, ln)
            if ln.startswith("**Tan**") or ln.startswith("**Hong**"):
                for r in p.runs: r.font.color.rgb = NAVY
        i += 1
    doc.save(HERE / "Transcript.docx")
    print("ok")


if __name__ == "__main__":
    main()
