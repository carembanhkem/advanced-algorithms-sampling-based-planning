"""Add animations to the deck built by build_deck.js.

    node slides/build_deck.js          (writes the deck and .clicks.json)
    python slides/animate.py           (animates the deck)

A fade transition on every slide and a "fade up" entrance for each click group. Every slide starts
with its first block visible; each click reveals the next group. The number of clicks per slide is
the `clicks` field in content_tan.js and content_hong.js.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.oxml.ns import qn

HERE = Path(__file__).resolve().parent
DECK = HERE / "Topic1_Slides.pptx"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"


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


def plan(items, clicks):
    """Split items (blocks or paragraphs) into click groups. First group is visible from the start."""
    assert 0 <= clicks < max(1, len(items)), (clicks, len(items))
    if clicks == 0:
        return [items]
    # first group: the first item; the rest split evenly into `clicks` groups
    rest = items[1:]
    groups = [items[:1]]
    for j in range(clicks):
        a = round(j * len(rest) / clicks)
        b = round((j + 1) * len(rest) / clicks)
        groups.append(rest[a:b])
    return groups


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


def main():
    clicks = json.loads((HERE / ".clicks.json").read_text(encoding="utf-8"))
    prs = Presentation(str(DECK))
    slides = list(prs.slides)
    assert len(slides) == len(clicks), (len(slides), len(clicks))
    for sl, n in zip(slides, clicks):
        fix_paragraph_props(sl)
        _, blocks, box = block_groups(sl)
        if box is not None:
            paras = [(box, i) for i, p in enumerate(box.text_frame.paragraphs) if p.text.strip()]
            click_groups = plan(paras, n)[1:]
        else:
            click_groups = [[(sh, None) for blk in g for sh in blk] for g in plan(blocks, n)[1:]]
        add_transition(sl)
        add_timing(sl, click_groups)
    prs.save(str(DECK))
    print(f"animated {len(slides)} slides, {sum(clicks)} clicks")


if __name__ == "__main__":
    main()
