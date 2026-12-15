"""Build Transcript.docx from transcript.json (written by build_deck.js)."""
import json
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor
HERE = Path(__file__).parent
slides = json.loads((HERE / "transcript.json").read_text(encoding="utf-8"))
doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(12)
doc.add_heading("Transcript: Sampling-Based Motion Planning (Topic 1)", 0)
words = sum(len(s["notes"].split()) for s in slides)
doc.add_paragraph(f"{len(slides)} slides, {words} words, about {round(words/150)} minutes at 150 words/min. "
                  "Speakers: Nguyen Nhat Tan slides 1-30 (Foundations + PRM), Hoang Phi Hong slides 31-60 (RRT family).")
prev = None
for s in slides:
    if s["speaker"] != prev:
        doc.add_heading(s['speaker'], 1); prev = s["speaker"]
    h = doc.add_heading(f"Slide {s['n']}: {s['title']}", 2)
    for r in h.runs: r.font.color.rgb = RGBColor(0x0B, 0x3C, 0x49)
    doc.add_paragraph(s["notes"])
doc.save(HERE / "Transcript.docx"); print("ok", words)
