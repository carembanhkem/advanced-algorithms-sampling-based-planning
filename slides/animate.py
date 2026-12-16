"""Add animations to the deck built by build_deck.js and write the speaker transcript.

    node slides/build_deck.js          (writes the deck and transcript.json)
    python slides/animate.py           (animates the deck, writes Transcript.md / Transcript.docx)

Animations follow the team's ML deck: a fade transition on every slide and a "fade up" entrance
for each click group. Every slide starts with its first block visible; each (CLICK) in the
transcript reveals the next block. The click cues are placed at sentence boundaries of the
speaker notes, so the number of (CLICK)s always equals the number of animation steps.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.util import Emu

HERE = Path(__file__).resolve().parent
DECK = HERE / "Topic1_Slides.pptx"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"

WPM = 150                 # speaking rate used for the time column
MAX_CLICKS = 3            # at most this many builds per slide, so the narration is not chopped up
DEMO_SECONDS = 25
SPEAKERS = {"Nguyen Nhat Tan": "Tan", "Hoang Phi Hong": "Hong"}

DEMO_RUN = "python examples/demo.py"
def demo_setup(tan, hong, demo_n):
    """tan, hong: (first, last) slide numbers; demo_n: slide with the live demo."""
    return f"""## Before recording

**Who records what.** Nhat Tan presents slides {tan[0]}–{tan[1]} (foundations and PRM), Phi Hong presents
slides {hong[0]}–{hong[1]} (the RRT family, informed sampling and our results). Each part must be at least
5 minutes. Record each part as its own clip in PowerPoint (Slide Show → Record) or with screen capture, then
join the clips. The handover is scripted: Tan's last sentence on slide {tan[1]} hands over, and Hong's first
sentence on slide {hong[0]} thanks Tan.

**Clicks.** Every slide opens with its first block already visible. At each **(CLICK)** press → (or
Space or click) once, then keep reading; the next block fades in. The number of (CLICK)s per slide is
listed in the table below and in the first line of each slide's speaker notes in PowerPoint. Slides
with 0 clicks have no animation; just read and move on.

**Live demo on slide {demo_n} (Hong, about {DEMO_SECONDS} s).** Prepare a terminal before recording:

1. Open PowerShell in the code folder:

   ```powershell
   cd "<project folder>\\topic1-sbp"
   ```

2. Do a dry run. It takes about 10 seconds, prints one line per planner and saves `examples\\demo.png`:

   ```powershell
   {DEMO_RUN}
   ```

3. Make it readable on video: run `cls`, enlarge the font (Ctrl + mouse wheel), type the command again
   and **do not press Enter yet**. Also open `examples\\demo.png` in the Photos app and leave it open.
4. Keep both windows next to the slide show, ready for Alt + Tab.

If a live switch is awkward, record the terminal and the picture as a separate 15-second clip and cut it
in at (DEMO)."""

DEMO_BLOCK = f"""> **(DEMO) — live run, about {DEMO_SECONDS} s.** Alt + Tab to the prepared terminal and press Enter on
>
> ```powershell
> {DEMO_RUN}
> ```
>
> When the four result lines appear, Alt + Tab to the picture `examples\\demo.png` and point at the four
> panels from left to right (RRT, RRT-Connect, RRT*, Informed RRT*). Then Alt + Tab back to the slides
> and continue. Setup: "Before recording" at the top of this file."""

DEMO_CUE = ("[DEMO] At (DEMO): switch to the prepared terminal, run python examples/demo.py, show "
            "examples/demo.png, switch back and continue. Setup: see 'Before recording' in slides/Transcript.md.")


# ----------------------------------------------------------------------------- slide anatomy

def block_groups(slide):
    """Shapes of the slide split into display blocks, using the objectNames set by build_deck.js.

    "b<k>-..." belongs to block k (b0 = static, b1 = visible from the start); "para-box" is a bullet
    list whose paragraphs are the blocks. Returns (static, blocks, para_box).
    """
    static, blocks, para_box = [], {}, None
    for sh in slide.shapes:
        if sh.is_placeholder:
            continue
        if sh.name == "para-box":
            para_box = sh
            continue
        m = re.match(r"b(\d+)-", sh.name)
        k = int(m.group(1)) if m else 0
        if k == 0:
            static.append(sh)
        else:
            blocks.setdefault(k, []).append(sh)
    return static, [blocks[k] for k in sorted(blocks)], para_box


def fix_paragraph_props(slide):
    """pptxgenjs writes one <a:pPr> per run; a paragraph may have only one, first. Keep the first."""
    for p in slide._element.iter(qn("a:p")):
        pprs = p.findall(qn("a:pPr"))
        for extra in pprs[1:]:
            p.remove(extra)
        if pprs and p.index(pprs[0]) != 0:
            p.remove(pprs[0])
            p.insert(0, pprs[0])


def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z\"'(])", text.strip())
    return [p for p in parts if p]


def plan(items, n_sent):
    """Split items (blocks or paragraphs) into click groups. First group is visible from the start."""
    n = len(items)
    clicks = max(0, min(n - 1, MAX_CLICKS, n_sent - 1))
    if clicks == 0:
        return [items], 0
    # first group: the first item; the rest split evenly into `clicks` groups
    rest = items[1:]
    groups = [items[:1]]
    for j in range(clicks):
        a = round(j * len(rest) / clicks)
        b = round((j + 1) * len(rest) / clicks)
        groups.append(rest[a:b])
    return groups, clicks


def place_clicks(text, clicks):
    """Insert (CLICK) markers at sentence boundaries, spread evenly after the first sentence(s)."""
    demo = "(DEMO)" in text
    sent = sentences(text)
    if clicks == 0:
        return " ".join(sent)
    n = len(sent)
    cut = sorted({max(1, min(n - 1, round((j + 1) * n / (clicks + 1)))) for j in range(clicks)})
    while len(cut) < clicks:              # collisions on short notes: take the next free boundary
        free = [k for k in range(1, n) if k not in cut]
        cut = sorted(cut + free[:clicks - len(cut)])
    out = []
    for i, s in enumerate(sent):
        if i in cut:
            out.append("\n\n(CLICK) ")
        elif i:
            out.append(" ")
        out.append(s)
    res = "".join(out)
    assert res.count("(CLICK)") == clicks
    assert ("(DEMO)" in res) == demo
    return res


# ----------------------------------------------------------------------------- timing XML

def effect(spid, ids, node, para=None):
    a, b, c, d, e = (next(ids) for _ in range(5))
    tgt = (f'<p:tgtEl><p:spTgt spid="{spid}"><p:txEl><p:pRg st="{para}" end="{para}"/></p:txEl></p:spTgt></p:tgtEl>'
           if para is not None else f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>')
    return (f'<p:par><p:cTn id="{a}" presetID="42" presetClass="entr" presetSubtype="0" fill="hold" '
            f'grpId="0" nodeType="{node}"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
            f'<p:set><p:cBhvr><p:cTn id="{b}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/>'
            f'</p:stCondLst></p:cTn>{tgt}<p:attrNameLst><p:attrName>style.visibility</p:attrName>'
            f'</p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>'
            f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{c}" dur="500"/>{tgt}'
            f'</p:cBhvr></p:animEffect>'
            f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{d}" dur="500" fill="hold"/>{tgt}'
            f'<p:attrNameLst><p:attrName>ppt_x</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst>'
            f'<p:tav tm="0"><p:val><p:strVal val="#ppt_x"/></p:val></p:tav><p:tav tm="100000"><p:val>'
            f'<p:strVal val="#ppt_x"/></p:val></p:tav></p:tavLst></p:anim>'
            f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{e}" dur="500" fill="hold"/>{tgt}'
            f'<p:attrNameLst><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst>'
            f'<p:tav tm="0"><p:val><p:strVal val="#ppt_y+.03"/></p:val></p:tav><p:tav tm="100000"><p:val>'
            f'<p:strVal val="#ppt_y"/></p:val></p:tav></p:tavLst></p:anim></p:childTnLst></p:cTn></p:par>')


def add_timing(slide, click_groups):
    """click_groups: list of lists of (shape, paragraph index or None)."""
    sld = slide._element
    for old in sld.findall(qn("p:timing")):
        sld.remove(old)
    if not click_groups:
        return
    ids = iter(range(3, 100000))
    clicks, bld = [], {}
    for g in click_groups:
        outer, inner = next(ids), next(ids)
        effs = [effect(sh.shape_id, ids, "clickEffect" if k == 0 else "withEffect", para)
                for k, (sh, para) in enumerate(g)]
        for sh, para in g:
            tag = etree.QName(sh._element).localname
            if tag == "sp":
                bld[sh.shape_id] = (f'<p:bldP spid="{sh.shape_id}" grpId="0" build="p"/>' if para is not None
                                    else f'<p:bldP spid="{sh.shape_id}" grpId="0" animBg="1"/>')
            elif tag == "graphicFrame":
                bld[sh.shape_id] = f'<p:bldGraphic spid="{sh.shape_id}" grpId="0"><p:bldAsOne/></p:bldGraphic>'
        clicks.append(
            f'<p:par><p:cTn id="{outer}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>'
            f'<p:childTnLst><p:par><p:cTn id="{inner}" fill="hold"><p:stCondLst><p:cond delay="0"/>'
            f'</p:stCondLst><p:childTnLst>{"".join(effs)}</p:childTnLst></p:cTn></p:par></p:childTnLst>'
            f'</p:cTn></p:par>')
    xml = (f'<p:timing xmlns:p="{P_NS}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" '
           f'nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" '
           f'dur="indefinite" nodeType="mainSeq"><p:childTnLst>{"".join(clicks)}</p:childTnLst></p:cTn>'
           f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond>'
           f'</p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl>'
           f'</p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst>'
           f'<p:bldLst>{"".join(bld.values())}</p:bldLst></p:timing>')
    anchor = sld.find(qn("p:transition"))
    if anchor is None:
        anchor = sld.find(qn("p:clrMapOvr"))
    if anchor is None:
        anchor = sld.find(qn("p:cSld"))
    anchor.addnext(etree.fromstring(xml))


def add_transition(slide):
    sld = slide._element
    for old in sld.findall(qn("p:transition")):
        sld.remove(old)
    tr = etree.fromstring(f'<p:transition xmlns:p="{P_NS}" spd="med"><p:fade/></p:transition>')
    anchor = sld.find(qn("p:clrMapOvr"))
    if anchor is None:
        anchor = sld.find(qn("p:cSld"))
    anchor.addnext(tr)


# ----------------------------------------------------------------------------- transcript

def mmss(s):
    return f"{int(s) // 60}:{int(s) % 60:02d}"


def words(script):
    return len(script.replace("(CLICK)", "").replace("(DEMO)", "").split())


def main():
    meta = json.loads((HERE / "transcript.json").read_text(encoding="utf-8"))
    prs = Presentation(str(DECK))
    slides = list(prs.slides)
    assert len(slides) == len(meta), (len(slides), len(meta))

    rows, t = [], 0
    for sl, m in zip(slides, meta):
        fix_paragraph_props(sl)
        static, blocks, box = block_groups(sl)
        notes = m["notes"].strip()
        n_sent = len(sentences(notes))
        if box is not None:
            paras = [(box, i) for i, p in enumerate(box.text_frame.paragraphs) if p.text.strip()]
            groups, clicks = plan(paras, n_sent)
            click_groups = groups[1:]
        else:
            groups, clicks = plan(blocks, n_sent)
            click_groups = [[(sh, None) for blk in g for sh in blk] for g in groups[1:]]
        add_transition(sl)
        add_timing(sl, click_groups)
        script = place_clicks(notes, clicks)
        who = SPEAKERS[m["speaker"]]
        dur = round(words(script) / WPM * 60) + (DEMO_SECONDS if "(DEMO)" in script else 0)
        cl = f"{clicks} click{'s' if clicks != 1 else ''}." if clicks else "No clicks."
        if "(DEMO)" in script:
            cl += f" Live demo, {DEMO_SECONDS} s included."
        header = f"{who.upper()} · {mmss(dur)} ({mmss(t)}–{mmss(t + dur)}). {cl}"
        tf = sl.notes_slide.notes_text_frame
        tf.text = header + "\n\n" + script + (f"\n\n{DEMO_CUE}" if "(DEMO)" in script else "")
        rows.append(dict(n=m["n"], title=m["title"], kind=m.get("kind"), part=m.get("part"), speaker=m["speaker"],
                         notes=notes, who=who, start=t, dur=dur, clicks=clicks, script=script))
        t += dur
    prs.save(str(DECK))

    # ------------------------------------------------------------------ Transcript.md
    tan = sum(r["dur"] for r in rows if r["who"] == "Tan")
    hong = sum(r["dur"] for r in rows if r["who"] == "Hong")
    n_clicks = sum(r["clicks"] for r in rows)
    rng = {w: (min(r["n"] for r in rows if r["who"] == w), max(r["n"] for r in rows if r["who"] == w)) for w in ("Tan", "Hong")}
    demo_n = next(r["n"] for r in rows if "(DEMO)" in r["script"])
    out = ["# Topic 1 · Sampling-Based Motion Planning — presentation transcript", "",
           f"Recorded video, {mmss(t)} in total at {WPM} words per minute: Nhat Tan {mmss(tan)} on slides "
           f"{rng['Tan'][0]}–{rng['Tan'][1]}, Phi Hong {mmss(hong)} on slides {rng['Hong'][0]}–{rng['Hong'][1]}. {n_clicks} animation clicks in all. Generated from the speaker "
           "notes in `slides/content_tan.js` and `slides/content_hong.js` by `slides/build_deck.js` and `slides/animate.py`; edit the notes or the "
           "scripts, not this file. (CLICK) marks the next animation step; (DEMO) marks the live demo.", "",
           "| # | Slide | Speaker | Time | Clicks |", "|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r['n']} | {r['title']} | {r['who']} | {mmss(r['start'])}–{mmss(r['start'] + r['dur'])} "
                   f"| {r['clicks']}{' + demo' if '(DEMO)' in r['script'] else ''} |")
    out += ["", demo_setup(rng["Tan"], rng["Hong"], demo_n), ""]
    prev = None
    for r in rows:
        if r["who"] != prev:
            name = "Nguyen Nhat Tan" if r["who"] == "Tan" else "Hoang Phi Hong"
            a_, b_ = rng[r["who"]]
            part = f"slides {a_}–{b_}: " + ("foundations and PRM" if r["who"] == "Tan" else
                                           "the RRT family, informed sampling and our results")
            total = tan if r["who"] == "Tan" else hong
            out += [f"# Part {1 if r['who'] == 'Tan' else 2} — {name} ({part}, {mmss(total)})", ""]
            prev = r["who"]
        script = r["script"]
        if "(DEMO)" in script:
            before, after = script.split("(DEMO)", 1)
            script = f"{before.rstrip()}\n\n{DEMO_BLOCK}\n\n{after.strip()}"
        out += [f"## {r['n']:02d} · {r['title']}", "",
                f"**{r['who']}** · {mmss(r['start'])}–{mmss(r['start'] + r['dur'])} · {mmss(r['dur'])} · "
                f"{r['clicks']} click{'s' if r['clicks'] != 1 else ''}", "", script, ""]
    (HERE / "Transcript.md").write_text("\n".join(out), encoding="utf-8")
    (HERE / "transcript.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"animated {len(rows)} slides, {n_clicks} clicks; talk {mmss(t)} (Tan {mmss(tan)}, Hong {mmss(hong)})")


if __name__ == "__main__":
    main()
