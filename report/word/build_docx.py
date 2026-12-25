"""Build an editable Word version of the report (HCMUT cover, same theme as the reference report).

    python report/word/build_docx.py

Needs: pandoc (3.x), python-docx, pymupdf, and a compiled LaTeX run of the report
(Topic1_Report.aux / .bbl or main.aux / .bbl) for cross-reference and citation numbers.
Output: report/Topic1_Report.docx. Equations become native Word equations; headings,
captions and the table of contents use Word's own numbering and fields.
"""
from __future__ import annotations

import copy
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import docx
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent
BUILD = HERE / "build"
OUT = REPORT / "Topic1_Report.docx"
PANDOC = shutil.which("pandoc") or str(Path.home() / "AppData/Local/Pandoc/pandoc.exe")

FONT = "Cambria"
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
LINK = RGBColor(0x00, 0x00, 0x80)

COVER = {
    "course_line": "Course project report of",
    "course": "ADVANCED ALGORITHMS (CO5115)",
    "topic_line": "Topic 1:",
    "title": ["INFORMED AND BATCH", "SAMPLING-BASED MOTION PLANNING"],
    "subtitle": "PRM, RRT, RRT* and Informed RRT*: theory, implementation and experiments",
    "lecturer": "Le Hong Trang",
    "members": [("Nguyen Nhat Tan", "2470892"), ("Hoang Phi Hong", "2570753")],
    "place_date": "HO CHI MINH CITY, DECEMBER 2026",
}

# ======================================================================= LaTeX helpers


def group_end(s: str, i: int) -> int:
    """s[i] == '{' (or '['); return index just past the matching close."""
    open_c = s[i]
    close_c = "}" if open_c == "{" else "]"
    depth = 0
    j = i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        if open_c == "[" and c == "]" and depth == 0:
            return j + 1
        if open_c == "{" and depth == 0:
            return j + 1
        j += 1
    raise ValueError("unbalanced group at %d: %s" % (i, s[i:i + 60]))


def arg(s: str, i: int):
    """Skip spaces, read one {...} group starting at/after i. Returns (content, end)."""
    while s[i] in " \n\t":
        i += 1
    if s[i] != "{":
        raise ValueError("expected { at: " + s[i:i + 40])
    e = group_end(s, i)
    return s[i + 1:e - 1], e


def opt(s: str, i: int):
    """Optional [...] at i (no spaces skipped). Returns (content or None, end)."""
    if i < len(s) and s[i] == "[":
        e = group_end(s, i)
        return s[i + 1:e - 1], e
    return None, i


def replace_cmd(s: str, name: str, fn, nargs: int = 1) -> str:
    """Replace every \\name{a}{b}... by fn(a, b, ...)."""
    pat = re.compile(r"\\" + re.escape(name) + r"(?![A-Za-z])")
    out, pos = [], 0
    while True:
        m = pat.search(s, pos)
        if not m:
            out.append(s[pos:])
            return "".join(out)
        args, e = [], m.end()
        for _ in range(nargs):
            a, e = arg(s, e)
            args.append(a)
        out.append(s[pos:m.start()])
        out.append(fn(*args))
        pos = e


# ======================================================================= numbers from LaTeX aux/bbl


def load_aux():
    for stem in ("Topic1_Report", "main"):
        aux = REPORT / f"{stem}.aux"
        if aux.exists() and (REPORT / f"{stem}.bbl").exists():
            return aux.read_text(encoding="utf-8", errors="replace"), (REPORT / f"{stem}.bbl").read_text(
                encoding="utf-8", errors="replace")
    sys.exit("compile the LaTeX report first (needs .aux and .bbl)")


def parse_labels(aux: str):
    labels = {}
    for m in re.finditer(r"\\newlabel\{([^}]*)@cref\}\{\{\[([a-zA-Z]+)\]\[[^\]]*\]\[[^\]]*\]([^}]*)\}", aux):
        labels[m.group(1)] = (m.group(2), m.group(3))
    return labels


REFNAME = {"chapter": ("Chapter", "Chapters"), "section": ("Section", "Sections"),
           "subsection": ("Section", "Sections"), "appendix": ("Appendix", "Appendices"),
           "figure": ("Figure", "Figures"), "table": ("Table", "Tables"),
           "equation": ("Eq.", "Eqs."), "theorem": ("Theorem", "Theorems"),
           "lemma": ("Lemma", "Lemmas"), "proposition": ("Proposition", "Propositions"),
           "corollary": ("Corollary", "Corollaries"), "definition": ("Definition", "Definitions"),
           "remark": ("Remark", "Remarks"), "algocf": ("Algorithm", "Algorithms"),
           "algorithm": ("Algorithm", "Algorithms")}


def fmt_ref(keys: str, labels, with_name=True):
    items = [k.strip() for k in keys.split(",") if k.strip()]
    nums, kinds = [], []
    for k in items:
        kind, num = labels.get(k, ("section", "??"))
        if kind == "equation":
            num = f"({num})"
        nums.append(num)
        kinds.append(kind)
    if not with_name:
        return ", ".join(nums)
    sing, plur = REFNAME.get(kinds[0], ("", ""))
    if len(nums) == 1:
        return f"{sing}~{nums[0]}"
    return f"{plur}~" + ", ".join(nums[:-1]) + " and " + nums[-1]


def parse_bbl(bbl: str):
    keys, texts = [], []
    body = bbl.split("\\begin{thebibliography}", 1)[1].split("\\end{thebibliography}")[0]
    for chunk in body.split("\\bibitem")[1:]:
        m = re.match(r"(\[[^\]]*\])?\{([^}]*)\}", chunk)
        keys.append(m.group(2))
        t = chunk[m.end():].replace("\\newblock", " ")
        t = re.sub(r"\{\\em\s+([^{}]*)\}", r"\\emph{\1}", t)
        t = re.sub(r"\s+", " ", t).strip()
        texts.append(t)
    return keys, texts


# ======================================================================= algorithm2e -> plain lines

KW = {"While": ("while", "do"), "For": ("for", "do"), "ForEach": ("foreach", "do"), "If": ("if", "then")}


def algo_lines(body: str, level: int, out: list):
    buf = []

    def flush():
        t = "".join(buf).strip()
        if t:
            out.append((level, t))
        buf.clear()

    i = 0
    while i < len(body):
        if body.startswith("\\;", i):
            flush()
            i += 2
            continue
        m = re.match(r"\\([A-Za-z]+)(\*?)", body[i:])
        if m:
            name, star = m.group(1), m.group(2)
            j = i + m.end()
            if name in KW:
                flush()
                c, j = arg(body, j)
                b, j = arg(body, j)
                k0, k1 = KW[name]
                out.append((level, f"\\textbf{{{k0}}} {c} \\textbf{{{k1}}}"))
                algo_lines(b, level + 1, out)
                i = j
                continue
            if name == "lIf":
                flush()
                c, j = arg(body, j)
                b, j = arg(body, j)
                inner = []
                algo_lines(b, 0, inner)
                out.append((level, f"\\textbf{{if}} {c} \\textbf{{then}} " + "; ".join(t for _, t in inner)))
                i = j
                continue
            if name == "eIf":
                flush()
                c, j = arg(body, j)
                a, j = arg(body, j)
                b, j = arg(body, j)
                out.append((level, f"\\textbf{{if}} {c} \\textbf{{then}}"))
                algo_lines(a, level + 1, out)
                out.append((level, "\\textbf{else}"))
                algo_lines(b, level + 1, out)
                i = j
                continue
            if name in ("KwIn", "KwOut"):
                flush()
                c, j = arg(body, j)
                out.append((level, ("\\textbf{Input:} " if name == "KwIn" else "\\textbf{Output:} ") + c))
                i = j
                continue
            if name == "tcp":
                c, j = arg(body, j)
                buf.append(" \\hfill ▷ " + c)
                i = j
                continue
            if name == "Return":
                buf.append("\\textbf{return}")
                i = j
                continue
            if name == "KwTo":
                buf.append("\\textbf{to}")
                i = j
                continue
        if body[i] == "$":
            e = body.index("$", i + 1) + 1
            buf.append(body[i:e])
            i = e
            continue
        if body[i] == "{":
            e = group_end(body, i)
            buf.append(body[i:e])
            i = e
            continue
        buf.append(body[i] if body[i] != "\n" else " ")
        i += 1
    flush()


# ======================================================================= preprocessing


def flatten(path: Path) -> str:
    s = path.read_text(encoding="utf-8")
    s = re.sub(r"(?m)(?<!\\)%.*$", "", s)

    def inc(m):
        p = REPORT / m.group(1)
        if p.suffix != ".tex":
            p = p.with_suffix(".tex")
        return flatten(p)

    return re.sub(r"\\input\{([^}]*)\}", inc, s)


class Pre:
    def __init__(self):
        aux, bbl = load_aux()
        self.labels = parse_labels(aux)
        self.bib_keys, self.bib_texts = parse_bbl(bbl)
        self.header_rows = []

    def run(self) -> str:
        src = flatten(REPORT / "main.tex")
        pre, body = src.split("\\begin{document}", 1)
        body = body.split("\\end{document}")[0]
        macros = "\n".join(l for l in pre.splitlines() if l.startswith("\\newcommand") and "todo" not in l
                           and "slides" not in l)
        abstract = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", body, re.S).group(1)
        body = re.sub(r"\\begin\{titlepage\}.*?\\end\{titlepage\}|\\tableofcontents|\\setcounter\{tocdepth\}\{1\}|\\begin\{abstract\}.*?\\end\{abstract\}", "", body, flags=re.S)
        body = "\\chapter*{Summary}\n" + abstract + "\n" + body

        # bibliography as an unnumbered chapter of numbered entries
        bib = "\\chapter*{References}\n" + "\n\n".join(
            f"⟦S=Bibliography⟧ [{i + 1}]\u00a0\u00a0 {t}" for i, t in enumerate(self.bib_texts))
        body = re.sub(r"\\bibliographystyle\{[^}]*\}\s*\\bibliography\{[^}]*\}", lambda m: bib, body)

        body = self.appendix(body)
        body = self.simple(body)
        body = self.algorithms(body)
        body = self.subfigures(body)
        body = self.floats(body)
        self.header_rows = []
        for m in re.finditer(r"\\begin\{(tabularx?)\}(.*?)\\end\{\1\}", body, re.S):
            tab = m.group(2)
            if "\\toprule" in tab and "\\midrule" in tab:
                self.header_rows.append(tab.split("\\toprule", 1)[1].split("\\midrule", 1)[0].count("\\\\"))
            else:
                self.header_rows.append(0)
        body = self.theorems(body)
        body = self.refs(body)
        return "\\documentclass{report}\n" + macros + "\n\\begin{document}\n" + body + "\n\\end{document}\n"

    # ------------------------------------------------------------------
    def appendix(self, s):
        if "\\appendix" not in s:
            return s
        a, b = s.split("\\appendix", 1)
        letters = iter("ABCDEFG")
        cur = {"L": "A", "n": 0}

        def chap(m):
            cur["L"], cur["n"] = next(letters), 0
            return f"\\chapter*{{Appendix {cur['L']}: {m.group(2)}}}"

        def sec(m):
            cur["n"] += 1
            return f"\\section*{{{cur['L']}.{cur['n']}~~{m.group(2)}}}"

        b = re.sub(r"\\(chapter|section)\{([^}]*)\}", lambda m: (chap if m.group(1) == "chapter" else sec)(m), b)
        return a + b

    def simple(self, s):
        s = re.sub(r"\{\\(?:small|footnotesize)\\begin\{verbatim\}", r"\\begin{verbatim}", s).replace("\\end{verbatim}}", "\\end{verbatim}")
        s = replace_cmd(s, "resizebox", lambda w, h, c: c, 3)
        s = re.sub(r"\\(scriptsize|footnotesize|small|tiny)\b", "", s)
        s = re.sub(r"\\setlength\{\\tabcolsep\}\{[^}]*\}|\\renewcommand\{\\arraystretch\}\{[^}]*\}", "", s)
        s = s.replace("\\addlinespace", "")
        s = re.sub(r"\$[^$]+\$", lambda m: m.group(0).replace("\\textsc{", "\\operatorname{"), s)
        s = re.sub(r"\\begin\{enumerate\}\[label=\(\\alph\*\)[^\]]*\]", r"\\begin{enumerate}[(a)]", s)
        s = re.sub(r"\\begin\{(itemize|description|enumerate)\}\[(?!\()[^\]]*\]", r"\\begin{\1}", s)
        def desc(m):
            inner = m.group(1)
            inner = re.sub(r"\\item\[((?:[^\[\]]|\[[^\]]*\])*)\]", lambda k: "\n\n\\textbf{" + k.group(1) + "}~ ", inner)
            return "\n\n" + inner + "\n\n"
        s = re.sub(r"\\begin\{description\}(.*?)\\end\{description\}", desc, s, flags=re.S)
        s = s.replace("width=\\linewidth", "width=1\\linewidth")
        s = replace_cmd(s, "todo", lambda t: "\\textbf{[TODO" + (": " + t if t.strip() else "") + "]}")
        s = replace_cmd(s, "slides", lambda t: "\n\n⟦S=SlidesNote⟧ Slides " + t + "\n\n")
        s = replace_cmd(s, "paragraph", lambda t: "\\textbf{" + t + "}~ ")
        s = re.sub(r"\\includegraphics(\[[^\]]*\])?\{([^}]*)\.pdf\}", r"\\includegraphics\1{\2.png}", s)
        # display equations with a number
        def eq(m):
            inner = m.group(1)
            lab = re.search(r"\\label\{([^}]*)\}", inner)
            inner = re.sub(r"\\label\{[^}]*\}", "", inner)
            num = self.labels.get(lab.group(1), ("", "?"))[1] if lab else ""
            return "\\[" + inner.strip() + (f"\\qquad\\text{{({num})}}" if num else "") + "\\]"
        s = re.sub(r"\\begin\{equation\}(.*?)\\end\{equation\}", eq, s, flags=re.S)
        return s

    def algorithms(self, s):
        n = 0

        def conv(m):
            nonlocal n
            n += 1
            body = m.group(1)
            cap = ""
            mc = re.search(r"\\caption\{", body)
            if mc:
                cap, e = arg(body, mc.end() - 1)
                body = body[:mc.start()] + body[e:]
            body = re.sub(r"\\label\{[^}]*\}", "", body)
            lines = []
            algo_lines(body, 0, lines)
            parts = [f"⟦S=AlgoTitle⟧ \\textbf{{Algorithm {n}:}} {cap}"]
            parts += [f"⟦S=AlgoL{min(lv, 4)}⟧ {t}" for lv, t in lines]
            return "\n\n" + "\n\n".join(parts) + "\n\n"

        return re.sub(r"\\begin\{algorithm\}(?:\[[^\]]*\])?(.*?)\\end\{algorithm\}", conv, s, flags=re.S)

    def subfigures(self, s):
        def conv(m):
            fig = m.group(0)
            if "subfigure" not in fig:
                return fig
            imgs, caps = [], []
            for sm in re.finditer(r"\\begin\{subfigure\}\{([^}]*)\\linewidth\}(.*?)\\end\{subfigure\}", fig, re.S):
                w, inner = sm.group(1), sm.group(2)
                f = re.search(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}", inner).group(1)
                c = re.search(r"\\caption\{([^}]*)\}", inner).group(1)
                imgs.append(f"\\includegraphics[width={w}\\linewidth]{{{f}}}")
                caps.append(c)
            rest = re.sub(r"\\begin\{subfigure\}.*?\\end\{subfigure\}|\\hfill", "", fig, flags=re.S)
            sub = "; ".join(f"({chr(97 + k)}) {c}" for k, c in enumerate(caps))
            rest = rest.replace("\\centering", "\\centering " + "\\quad ".join(imgs), 1)
            rest = re.sub(r"\\caption\{", lambda _: "\\caption{" + sub + ". ", rest, count=1)
            return rest

        return re.sub(r"\\begin\{figure\}.*?\\end\{figure\}", conv, s, flags=re.S)

    def floats(self, s):
        """Number figures/tables per chapter (as LaTeX does) and collect booktabs header rows."""
        out, pos, chap, cnt = [], 0, 0, {"figure": 0, "table": 0}
        pat = re.compile(r"\\chapter(\*?)\{|\\begin\{(figure|table)\}|\\begin\{(tabularx?)\}")
        while True:
            m = pat.search(s, pos)
            if not m:
                out.append(s[pos:])
                break
            out.append(s[pos:m.start()])
            if m.group(0).startswith("\\chapter"):
                if not m.group(1):
                    chap += 1
                    cnt = {"figure": 0, "table": 0}
                out.append(m.group(0))
                pos = m.end()
                continue
            if m.group(3):  # a tabular: count header rows (between toprule and first midrule)
                end = s.index("\\end{" + m.group(3) + "}", m.end())
                tab = s[m.start():end]
                if "\\toprule" in tab and "\\midrule" in tab:
                    head = tab.split("\\toprule", 1)[1].split("\\midrule", 1)[0]
                    self.header_rows.append(head.count("\\\\"))
                else:
                    self.header_rows.append(0)
                out.append(m.group(0))
                pos = m.end()
                continue
            kind = m.group(2)
            end = s.index("\\end{" + kind + "}", m.end())
            env = s[m.start():end]
            if "\\caption{" not in env:
                out.append(env)
                pos = end
                continue
            cnt[kind] += 1
            num = f"{chap}.{cnt[kind]}"
            lab = re.search(r"\\label\{([^}]*)\}", env)
            if lab and lab.group(1) in self.labels and self.labels[lab.group(1)][1] != num:
                print(f"  note: {lab.group(1)} numbered {num}, LaTeX says {self.labels[lab.group(1)][1]}")
            env = re.sub(r"\\caption\{", lambda _: f"\\caption{{⟦CAP={kind.title()}={num}⟧", env, count=1)
            out.append(env)
            pos = end
        return "".join(out)

    def theorems(self, s):
        names = ["theorem", "lemma", "proposition", "corollary", "definition", "remark"]
        out, pos, chap, n = [], 0, 0, 0
        pat = re.compile(r"\\chapter(\*?)\{|\\begin\{(" + "|".join(names) + r"|proof)\}|\\end\{(" +
                         "|".join(names) + r"|proof)\}")
        while True:
            m = pat.search(s, pos)
            if not m:
                out.append(s[pos:])
                break
            out.append(s[pos:m.start()])
            pos = m.end()
            if m.group(0).startswith("\\chapter"):
                if not m.group(1):
                    chap, n = chap + 1, 0
                out.append(m.group(0))
            elif m.group(2):
                kind = m.group(2)
                o, pos = opt(s, pos)
                lab = re.match(r"\s*\\label\{[^}]*\}", s[pos:])
                if lab:
                    pos += lab.end()
                if kind == "proof":
                    out.append("\n\n\\emph{Proof.}~ ")
                else:
                    n += 1
                    head = f"\\textbf{{{kind.title()} {chap}.{n}}}" + (f" ({o})" if o else "") + ".~ "
                    out.append("\n\n" + head)
            else:
                out.append("\\hfill$\\square$\n\n" if m.group(3) == "proof" else "\n\n")
        return "".join(out)

    def refs(self, s):
        s = replace_cmd(s, "Cref", lambda k: fmt_ref(k, self.labels))
        s = replace_cmd(s, "cref", lambda k: fmt_ref(k, self.labels))
        s = replace_cmd(s, "eqref", lambda k: fmt_ref(k, self.labels, with_name=False))
        s = replace_cmd(s, "ref", lambda k: fmt_ref(k, self.labels, with_name=False))

        def cite(keys):
            nums = sorted(self.bib_keys.index(k.strip()) + 1 for k in keys.split(",") if k.strip() in self.bib_keys)
            return "[" + ", ".join(map(str, nums)) + "]"

        s = re.sub(r"\\cite\{([^}]*)\}", lambda m: cite(m.group(1)), s)
        s = re.sub(r"\\label\{[^}]*\}", "", s)
        return s


# ======================================================================= pandoc AST filter


def ast_filter(doc):
    def is_marker(inl):
        return inl and inl[0]["t"] == "Str" and inl[0]["c"].startswith("⟦S=")

    def blocks(bl):
        res = []
        for b in bl:
            t = b["t"]
            if t in ("Para", "Plain") and is_marker(b["c"]):
                first = b["c"][0]["c"]
                name, rest = first[3:].split("⟧", 1)
                inl = b["c"][1:]
                if rest:
                    inl = [{"t": "Str", "c": rest}] + inl
                while inl and inl[0]["t"] == "Space":
                    inl = inl[1:]
                res.append({"t": "Div", "c": [["", [], [["custom-style", name]]], [{"t": "Para", "c": inl}]]})
                continue
            if t in ("Div",):
                b["c"][1] = blocks(b["c"][1])
            elif t in ("BlockQuote",):
                b["c"] = blocks(b["c"])
            elif t in ("BulletList", "OrderedList"):
                items = b["c"] if t == "BulletList" else b["c"][1]
                for k, it in enumerate(items):
                    items[k] = blocks(it)
            elif t == "DefinitionList":
                for item in b["c"]:
                    item[1] = [blocks(d) for d in item[1]]
            elif t == "Figure":
                b["c"][2] = blocks(b["c"][2])
            res.append(b)
        return res

    doc["blocks"] = blocks(doc["blocks"])
    return doc


# ======================================================================= Word post-processing


def set_cell_border(cell, **edges):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)
    for edge, (val, sz) in edges.items():
        el = borders.find(qn(f"w:{edge}"))
        if el is None:
            el = OxmlElement(f"w:{edge}")
            borders.append(el)
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")


def para_border(p_or_style_pPr, **edges):
    pPr = p_or_style_pPr
    pBdr = pPr.find(qn("w:pBdr"))
    if pBdr is None:
        pBdr = OxmlElement("w:pBdr")
        pPr.append(pBdr)
    for edge, (val, sz) in edges.items():
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "2")
        el.set(qn("w:color"), "000000")
        pBdr.append(el)


def add_field(paragraph, instr: str, result: str, rpr=None):
    """Complex field with a cached result so it displays before an update."""
    def run_with(el):
        r = OxmlElement("w:r")
        if rpr is not None:
            r.append(copy.deepcopy(rpr))
        r.append(el)
        return r

    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {instr} "
    sep = OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.set(qn("xml:space"), "preserve"); t.text = result
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
    return [run_with(b), run_with(it), run_with(sep), run_with(t), run_with(e)]


def style_font(style, size=None, bold=None, italic=None, color=None, font=FONT):
    f = style.font
    f.name = font
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts"); rpr.append(rfonts)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(a), font)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rfonts.get(qn(a)) is not None:
            del rfonts.attrib[qn(a)]
    if size: f.size = Pt(size)
    if bold is not None: f.bold = bold
    if italic is not None: f.italic = italic
    if color is not None: f.color.rgb = color


def get_style(d, name, base="Normal"):
    for st in d.styles:
        if st.name == name:
            return st
    if True:
        st = d.styles.add_style(name, 1)
        st.base_style = d.styles[base]
        return st


def setup_styles(d):
    st = d.styles
    normal = st["Normal"]
    style_font(normal, 11)
    pf = normal.paragraph_format
    pf.space_after = Pt(4); pf.space_before = Pt(0); pf.line_spacing = 1.08
    for name in ("Body Text", "First Paragraph", "Compact"):
        s = get_style(d, name)
        style_font(s, 11)
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        s.paragraph_format.first_line_indent = Cm(0)
        s.paragraph_format.space_after = Pt(4 if name != "Compact" else 1)
        s.paragraph_format.space_before = Pt(0)
    heads = {1: (17, 0, 14), 2: (13, 14, 6), 3: (11.5, 10, 4), 4: (11, 8, 3)}
    for lv, (size, before, after) in heads.items():
        s = st[f"Heading {lv}"]
        style_font(s, size, bold=True, italic=False, color=RGBColor(0, 0, 0))
        s.paragraph_format.space_before = Pt(before)
        s.paragraph_format.space_after = Pt(after)
        s.paragraph_format.keep_with_next = True
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        s.paragraph_format.page_break_before = (lv == 1)
    for name in ("Title", "Subtitle", "Author", "Date", "Abstract"):
        try: style_font(st[name])
        except KeyError: pass
    for name, italic in (("Image Caption", False), ("Table Caption", False), ("Caption", False)):
        s = get_style(d, name)
        style_font(s, 9.5, bold=False, italic=italic, color=RGBColor(0, 0, 0))
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        s.paragraph_format.space_before = Pt(3)
        s.paragraph_format.space_after = Pt(9)
        s.paragraph_format.keep_with_next = (name == "Table Caption")
    cf = get_style(d, "Captioned Figure")
    cf.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cf.paragraph_format.keep_with_next = True
    fig = get_style(d, "Figure")
    fig.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fig.paragraph_format.keep_with_next = True
    try:
        style_font(st["Hyperlink"], color=LINK)
    except KeyError:
        pass
    sc = get_style(d, "Source Code")
    style_font(sc, 8.5, font="Consolas")
    sc.paragraph_format.space_after = Pt(0)
    try:
        style_font(st["Verbatim Char"], 8.5, font="Consolas")
    except KeyError:
        pass
    # algorithm block
    at = get_style(d, "AlgoTitle")
    style_font(at, 10)
    at.paragraph_format.space_before = Pt(8); at.paragraph_format.space_after = Pt(2)
    at.paragraph_format.keep_with_next = True
    para_border(at.element.get_or_add_pPr(), top=("single", 12), bottom=("single", 6))
    for lv in range(5):
        s = get_style(d, f"AlgoL{lv}")
        style_font(s, 10)
        s.paragraph_format.left_indent = Cm(0.3 + 0.6 * lv)
        s.paragraph_format.space_after = Pt(0)
        s.paragraph_format.keep_with_next = True
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    bib = get_style(d, "Bibliography")
    style_font(bib, 10)
    bib.paragraph_format.left_indent = Cm(0.9)
    bib.paragraph_format.first_line_indent = Cm(-0.9)
    bib.paragraph_format.space_after = Pt(3)
    bib.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    sn = get_style(d, "SlidesNote")
    style_font(sn, 8.5, italic=True, color=RGBColor(0x6B, 0x7B, 0x8C))
    sn.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    sn.paragraph_format.space_before = Pt(0); sn.paragraph_format.space_after = Pt(0)
    sn.paragraph_format.keep_with_next = True


def heading_numbering(d):
    """Multilevel list 1 / 1.1 / 1.1.1 linked to Heading 1-3, so Word renumbers on edit."""
    numbering = d.part.numbering_part.element
    ids = [int(a.get(qn("w:abstractNumId"))) for a in numbering.findall(qn("w:abstractNum"))]
    aid = max(ids + [0]) + 1
    an = OxmlElement("w:abstractNum"); an.set(qn("w:abstractNumId"), str(aid))
    mlt = OxmlElement("w:multiLevelType"); mlt.set(qn("w:val"), "multilevel"); an.append(mlt)
    for lv in range(3):
        l = OxmlElement("w:lvl"); l.set(qn("w:ilvl"), str(lv))
        for tag, val in (("w:start", "1"), ("w:numFmt", "decimal"), ("w:pStyle", f"Heading{lv + 1}"),
                         ("w:suff", "tab"), ("w:lvlText", ".".join(f"%{k + 1}" for k in range(lv + 1))),
                         ("w:lvlJc", "left")):
            e = OxmlElement(tag); e.set(qn("w:val"), val); l.append(e)
        ppr = OxmlElement("w:pPr")
        tabs = OxmlElement("w:tabs"); tab = OxmlElement("w:tab")
        w = [850, 850, 1050][lv]
        tab.set(qn("w:val"), "num"); tab.set(qn("w:pos"), str(w)); tabs.append(tab); ppr.append(tabs)
        ind = OxmlElement("w:ind"); ind.set(qn("w:left"), str(w)); ind.set(qn("w:hanging"), str(w)); ppr.append(ind)
        l.append(ppr)
        an.append(l)
    first_num = numbering.find(qn("w:num"))
    if first_num is not None:
        first_num.addprevious(an)
    else:
        numbering.append(an)
    nids = [int(n.get(qn("w:numId"))) for n in numbering.findall(qn("w:num"))]
    nid = max(nids + [0]) + 1
    num = OxmlElement("w:num"); num.set(qn("w:numId"), str(nid))
    a = OxmlElement("w:abstractNumId"); a.set(qn("w:val"), str(aid)); num.append(a)
    numbering.append(num)
    for lv in range(3):
        pPr = d.styles[f"Heading {lv + 1}"].element.get_or_add_pPr()
        numPr = OxmlElement("w:numPr")
        il = OxmlElement("w:ilvl"); il.set(qn("w:val"), str(lv)); numPr.append(il)
        ni = OxmlElement("w:numId"); ni.set(qn("w:val"), str(nid)); numPr.append(ni)
        pPr.insert(0, numPr)


def no_number(p):
    pPr = p._p.get_or_add_pPr()
    numPr = OxmlElement("w:numPr")
    ni = OxmlElement("w:numId"); ni.set(qn("w:val"), "0"); numPr.append(ni)
    il = OxmlElement("w:ilvl"); il.set(qn("w:val"), "0"); numPr.insert(0, il)
    pPr.insert(0, numPr)


def fix_unnumbered(d, pre_unnumbered):
    for p in d.paragraphs:
        if p.style.name.startswith("Heading") and p.text.strip() in pre_unnumbered:
            no_number(p)


def fix_captions(d):
    for p in d.paragraphs:
        if "⟦CAP=" not in p.text:
            continue
        m = re.search(r"⟦CAP=(\w+)=(\d+)\.(\d+)⟧", p.text)
        kind, ch, k = m.group(1), m.group(2), m.group(3)
        # remove the marker from the runs that hold it
        for r in p.runs:
            if "⟦CAP=" in r.text:
                r.text = r.text.replace(m.group(0), "")
                break
        else:  # marker split over runs: rebuild text of the first runs
            full = "".join(r.text for r in p.runs).replace(m.group(0), "", 1)
            for r in p.runs[1:]:
                r.text = ""
            p.runs[0].text = full
        rpr = OxmlElement("w:rPr"); b = OxmlElement("w:b"); rpr.append(b)
        first = p._p.find(qn("w:r"))
        runs = []
        lab = OxmlElement("w:r"); lab.append(copy.deepcopy(rpr))
        t = OxmlElement("w:t"); t.set(qn("xml:space"), "preserve"); t.text = f"{kind} "; lab.append(t)
        runs.append(lab)
        runs += add_field(p, "STYLEREF 1 \\s", ch, rpr)
        dot = copy.deepcopy(lab); dot.find(qn("w:t")).text = "."
        runs.append(dot)
        runs += add_field(p, f"SEQ {kind} \\* ARABIC \\s 1", k, rpr)
        colon = copy.deepcopy(lab); colon.find(qn("w:t")).text = ": "
        runs.append(colon)
        for r in runs:
            if first is not None:
                first.addprevious(r)
            else:
                p._p.append(r)


def style_tables(d, header_rows):
    tables = [t for t in d.tables if not t._tbl.findall(".//" + qn("w:drawing"))]
    for t in d.tables:
        if t._tbl.findall(".//" + qn("w:drawing")):
            for row in t.rows:
                for c in row.cells:
                    set_cell_border(c, left=("nil", 0), right=("nil", 0), top=("nil", 0), bottom=("nil", 0))
    if len(tables) != len(header_rows):
        print(f"  note: {len(tables)} tables in Word, {len(header_rows)} tabulars in LaTeX")
    for ti, tb in enumerate(tables):
        hr = header_rows[ti] if ti < len(header_rows) else 1
        tb.alignment = WD_TABLE_ALIGNMENT.CENTER
        tblPr = tb._tbl.tblPr
        for old in tblPr.findall(qn("w:tblStyle")):
            tblPr.remove(old)
        rows = tb.rows
        n = len(rows)
        for ri, row in enumerate(rows):
            for c in row.cells:
                edges = {"left": ("nil", 0), "right": ("nil", 0), "top": ("nil", 0), "bottom": ("nil", 0)}
                if ri == 0:
                    edges["top"] = ("single", 12)
                if ri == n - 1:
                    edges["bottom"] = ("single", 12)
                if hr and ri == hr - 1:
                    edges["bottom"] = ("single", 6)
                set_cell_border(c, **edges)
                for p in c.paragraphs:
                    p.paragraph_format.space_after = Pt(1)
                    p.paragraph_format.space_before = Pt(1)
                    p.paragraph_format.alignment = p.paragraph_format.alignment
                    for r in p.runs:
                        r.font.size = Pt(8.5 if n > 20 else 9)
                        if ri < hr:
                            r.font.bold = True
            if ri < hr:
                trPr = row._tr.get_or_add_trPr()
                th = OxmlElement("w:tblHeader"); trPr.append(th)


def algo_bottom_rules(d):
    ps = d.paragraphs
    for i, p in enumerate(ps):
        if p.style.name.startswith("AlgoL"):
            nxt = ps[i + 1].style.name if i + 1 < len(ps) else ""
            if not nxt.startswith("AlgoL"):
                para_border(p._p.get_or_add_pPr(), bottom=("single", 12))
                p.paragraph_format.space_after = Pt(10)
                p.paragraph_format.keep_with_next = False


def color_todos(d):
    for p in d.paragraphs + [p for t in d.tables for row in t.rows for c in row.cells for p in c.paragraphs]:
        for r in p.runs:
            if "[TODO" in r.text or (r.text.endswith("]") and r.font.bold and "TODO" in p.text):
                r.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)


def build_cover(d):
    body = d.element.body
    first = body[0]
    paras = []

    def P(text="", size=11, bold=False, italic=False, before=0, after=0, upper=False):
        p = d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.keep_with_next = False
        p.style = d.styles["Normal"]
        if text:
            r = p.add_run(text)
            r.font.size = Pt(size); r.bold = bold; r.italic = italic; r.font.name = FONT
        paras.append(p)
        return p

    P("VIET NAM NATIONAL UNIVERSITY HO CHI MINH CITY", 13, True, before=36, after=6)
    P("HO CHI MINH CITY UNIVERSITY OF TECHNOLOGY", 13, True, after=6)
    P("FACULTY OF COMPUTER SCIENCE AND ENGINEERING", 13, True, after=18)
    lp = P(after=30)
    lp.add_run().add_picture(str(REPORT / "figures" / "01_logobachkhoasang.png"), width=Cm(5.6))
    P(COVER["course_line"], 11.5, italic=True, after=6)
    P(COVER["course"], 15, True, after=30)
    P(COVER["topic_line"], 11.5, italic=True, after=6)
    tp = P(after=6)
    for k, line in enumerate(COVER["title"]):
        r = tp.add_run(line); r.font.size = Pt(19); r.bold = True; r.font.name = FONT
        if k < len(COVER["title"]) - 1:
            r.add_break()
    P(COVER["subtitle"], 13, True, after=30)
    lec = P(after=24)
    r = lec.add_run("Lecturer:\u2003"); r.bold = True; r.font.size = Pt(12.5)
    r = lec.add_run(COVER["lecturer"]); r.bold = True; r.font.size = Pt(12.5)

    tb = d.add_table(rows=1 + len(COVER["members"]), cols=2)
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = (Cm(6.2), Cm(4.4))
    for ri, row in enumerate(tb.rows):
        vals = ("Member", "Student's ID") if ri == 0 else COVER["members"][ri - 1]
        for ci, c in enumerate(row.cells):
            c.width = widths[ci]
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            c.paragraphs[0].paragraph_format.space_before = Pt(4)
            c.paragraphs[0].paragraph_format.space_after = Pt(4)
            rr = c.paragraphs[0].add_run(vals[ci]); rr.font.size = Pt(10.5); rr.bold = ri == 0
            set_cell_border(c, top=("single", 6), bottom=("single", 6), left=("single", 6), right=("single", 6))
    spacer = P(after=0)
    spacer.paragraph_format.space_before = Pt(70)
    last = P(COVER["place_date"], 13, True)

    # move everything to the top of the body, in order
    for el in [p._p for p in paras[:-2]] + [tb._tbl] + [spacer._p, last._p]:
        first.addprevious(el)
    # section break after the cover (cover section gets a page border, no page number)
    brk = OxmlElement("w:p"); pPr = OxmlElement("w:pPr")
    sect = copy.deepcopy(body.find(qn("w:sectPr")))
    for child in list(sect):
        if child.tag in (qn("w:footerReference"), qn("w:headerReference"), qn("w:pgNumType"), qn("w:titlePg")):
            sect.remove(child)
    borders = OxmlElement("w:pgBorders"); borders.set(qn("w:offsetFrom"), "page")
    for edge in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "thickThinMediumGap"); e.set(qn("w:sz"), "24")
        e.set(qn("w:space"), "24"); e.set(qn("w:color"), "000000")
        borders.append(e)
    pgMar = sect.find(qn("w:pgMar"))
    pgMar.addnext(borders)
    pPr.append(sect); brk.append(pPr)
    first.addprevious(brk)


def contents_page(d):
    """Insert 'Contents' + TOC field after the Summary chapter, before the first numbered chapter."""
    ps = d.paragraphs
    target = None
    seen_summary = False
    for p in ps:
        if p.style.name == "Heading 1":
            if p.text.strip() == "Summary":
                seen_summary = True
                continue
            if seen_summary:
                target = p
                break
    h = OxmlElement("w:p")
    target._p.addprevious(h)
    from docx.text.paragraph import Paragraph
    hp = Paragraph(h, target._parent)
    hp.style = d.styles["Heading 1"]
    hp.add_run("Contents")
    no_number(hp)
    tp_el = OxmlElement("w:p")
    target._p.addprevious(tp_el)
    tp = Paragraph(tp_el, target._parent)
    for r in add_field(tp, 'TOC \\o "1-3" \\h \\z \\u', "Right-click here and choose Update Field to build the table of contents."):
        tp._p.append(r)


def footer_page_numbers(d):
    sec = d.sections[-1]
    sec.footer.is_linked_to_previous = False
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in add_field(fp, "PAGE", "1"):
        fp._p.append(r)
    sectPr = sec._sectPr
    pg = sectPr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType"); sectPr.append(pg)
    pg.set(qn("w:start"), "1")
    for s in d.sections:
        s.page_width, s.page_height = Cm(21.0), Cm(29.7)
        s.left_margin = s.right_margin = Cm(2.2)
        s.top_margin = s.bottom_margin = Cm(2.2)
    # first (cover) section: empty footer of its own
    cov = d.sections[0]
    cov.footer.is_linked_to_previous = False


def update_fields_on_open(d):
    settings = d.settings.element
    u = OxmlElement("w:updateFields"); u.set(qn("w:val"), "true")
    settings.append(u)


def first_paragraph_fix(d):
    """Pandoc output starts with Summary; first Heading 1 after the cover must not force an extra page."""
    for p in d.paragraphs:
        if p.style.name == "Heading 1":
            p.paragraph_format.page_break_before = False
            break


# ======================================================================= main


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    import pymupdf
    for pdf in (REPORT / "figures").glob("*.pdf"):
        png = BUILD / (pdf.stem + ".png")
        if not png.exists() or png.stat().st_mtime < pdf.stat().st_mtime:
            pymupdf.open(pdf)[0].get_pixmap(dpi=220).save(png)

    pre = Pre()
    tex = pre.run()
    (BUILD / "flat.tex").write_text(tex, encoding="utf-8")
    unnumbered = {m.group(1).strip() for m in re.finditer(r"\\(?:chapter|section)\*\{([^}]*)\}", tex)}
    unnumbered = {re.sub(r"\\quad\s*", "\u2003", u).replace("\\", "") for u in unnumbered}

    js = subprocess.run([PANDOC, str(BUILD / "flat.tex"), "-f", "latex", "-t", "json"],
                        capture_output=True, check=True, cwd=REPORT).stdout
    doc = ast_filter(json.loads(js))
    (BUILD / "flat.json").write_text(json.dumps(doc), encoding="utf-8")
    raw = BUILD / "raw.docx"
    subprocess.run([PANDOC, str(BUILD / "flat.json"), "-f", "json", "-o", str(raw),
                    f"--resource-path={REPORT / 'figures'};{BUILD}"], check=True, cwd=REPORT)

    d = docx.Document(str(raw))
    setup_styles(d)
    heading_numbering(d)
    # unnumbered headings: Summary, References, appendices (Word text uses the em-space from \quad)
    for p in d.paragraphs:
        if p.style.name.startswith("Heading"):
            txt = p.text.strip()
            if (txt in ("Summary", "References") and p.style.name == "Heading 1") or \
                    txt.startswith("Appendix ") or re.match(r"^[A-G]\.\d", txt):
                no_number(p)
    fix_captions(d)
    style_tables(d, pre.header_rows)
    algo_bottom_rules(d)
    color_todos(d)
    contents_page(d)
    first_paragraph_fix(d)
    for sct in d.sections:
        sct.page_width, sct.page_height = Cm(21.0), Cm(29.7)
        sct.left_margin = sct.right_margin = Cm(2.2)
        sct.top_margin = sct.bottom_margin = Cm(2.2)
    build_cover(d)
    footer_page_numbers(d)
    update_fields_on_open(d)
    d.core_properties.title = "Informed and Batch Sampling-Based Motion Planning"
    d.core_properties.author = "Nguyen Nhat Tan; Hoang Phi Hong"
    d.save(str(OUT))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
