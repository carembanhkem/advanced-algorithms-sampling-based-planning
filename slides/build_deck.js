// Build the knowledge deck + transcript from slides/content.js
//   NODE_PATH=<folder with pptxgenjs>/node_modules node slides/build_deck.js
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const HERE = __dirname;
const SLIDES = require("./content.js");
const OUT_PPTX = path.join(HERE, "Topic1_Sampling_Based_Planning_Animated.pptx");
const SKILL = process.env.PPTX_SKILL_DIR;

const THEME = {
  name: "Sampling Planning",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B2A33", lt1: "FFFFFF", dk2: "0B3C49", lt2: "E8F1F2",
    accent1: "2E7F86", accent2: "F2A541", accent3: "C8553D", accent4: "5B8E7D",
    accent5: "8A9BA8", accent6: "3D4F5C", hlink: "2E7F86", folHlink: "5B8E7D",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Sampling-Based Motion Planning";
pres.subject = "Advanced Algorithms course project, Topic 1";
const C = pres.SchemeColor;

const W = 13.333, M = 0.6, CW = W - 2 * M; // content width 12.133
const TOP = 1.45, BOT = 6.75;

// ---------------------------------------------------------------- layouts
pres.defineSlideMaster({
  title: "TITLE",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 2.0, w: 7.6, h: 1.7, fontSize: 44, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "sub", type: "body", x: M, y: 3.8, w: 7.6, h: 0.9, fontSize: 24, color: C.accent2, valign: "top" }, text: "" } },
    { placeholder: { options: { name: "meta", type: "body", x: M, y: 6.0, w: 7.6, h: 0.8, fontSize: 14, color: C.background2, valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "SECTION",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "num", type: "body", x: M, y: 1.4, w: 3, h: 1.4, fontSize: 72, bold: true, color: C.accent2, fontFace: THEME.headFontFace }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: M, y: 2.9, w: 7.4, h: 1.5, fontSize: 40, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "top", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "sub", type: "body", x: M, y: 4.5, w: 7.4, h: 1.0, fontSize: 20, color: C.background2, valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.35, w: CW, h: 0.9, fontSize: 32, bold: true, color: C.text2, fontFace: THEME.headFontFace, valign: "middle", margin: 0 }, text: "" } },
    { text: { text: "Sampling-Based Motion Planning · Topic 1", options: { x: M, y: 6.95, w: 8, h: 0.35, fontSize: 10, color: C.accent5, margin: 0 } } },
  ],
  slideNumber: { x: 12.15, y: 6.95, w: 0.6, h: 0.35, fontSize: 10, color: C.accent5, align: "right" },
});

// ---------------------------------------------------------------- helpers
function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}
function fitImage(slide, rel, box, name) {
  const file = path.join(HERE, rel);
  const s = pngSize(file);
  const ar = s.w / s.h;
  let w = box.w, h = box.w / ar;
  if (h > box.h) { h = box.h; w = h * ar; }
  const x = box.x + (box.w - w) / 2, y = box.y + (box.h - h) / 2;
  slide.addImage({ path: file, x, y, w, h, objectName: name, altText: name });
  return { x, y, w, h };
}
function bulletRuns(items, size = 17) {
  return items.map((t, i) => ({
    text: t,
    options: { bullet: { indent: 18 }, breakLine: i < items.length - 1, paraSpaceAfter: 10, fontSize: size, color: C.text1 },
  }));
}
function numCircle(slide, x, y, n, color, d = 0.5) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color }, line: { color, width: 0 }, objectName: `badge-${n}` });
  slide.addText(String(n), { x, y, w: d, h: d, fontSize: 16, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true });
}
function card(slide, x, y, w, h, fill, name) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: name });
}
function caption(slide, text, x, y, w) {
  slide.addText(text, { x, y, w, h: 0.45, fontSize: 12, italic: true, color: C.accent6, align: "center", valign: "top", margin: 0, isTextBox: true });
}
function content(s) {
  const slide = pres.addSlide({ masterName: "CONTENT", sectionTitle: s.part });
  slide.addText(s.title, { placeholder: "title" });
  return slide;
}

// ---------------------------------------------------------------- slide kinds
const builders = {
  title(s) {
    const slide = pres.addSlide({ masterName: "TITLE", sectionTitle: s.part });
    slide.addText(s.title, { placeholder: "title" });
    slide.addText(s.subtitle, { placeholder: "sub" });
    slide.addText(s.meta, { placeholder: "meta" });
    card(slide, 8.75, 1.0, 4.0, 4.0, C.background1, "title-figure-frame");
    fitImage(slide, "../assets/figures/rrt_tree.png", { x: 8.9, y: 1.15, w: 3.7, h: 3.7 }, "RRT tree illustration");
    return slide;
  },
  section(s) {
    const slide = pres.addSlide({ masterName: "SECTION", sectionTitle: s.part });
    slide.addText(s.num, { placeholder: "num" });
    slide.addText(s.title, { placeholder: "title" });
    slide.addText(s.subtitle, { placeholder: "sub" });
    const img = s.part === "PRM" ? "prm_roadmap.png" : "rrt_vs_rrtstar.png";
    const box = s.part === "PRM" ? { x: 8.85, y: 1.25, w: 3.8, h: 3.8 } : { x: 8.4, y: 1.6, w: 4.4, h: 2.4 };
    card(slide, box.x - 0.15, box.y - 0.15, box.w + 0.3, box.h + 0.3, C.background1, "section-figure-frame");
    fitImage(slide, "../assets/figures/" + img, box, "section illustration");
    return slide;
  },
  figure(s) {
    const slide = content(s);
    slide.addText(bulletRuns(s.bullets), { x: M, y: TOP + 0.1, w: 5.7, h: 4.9, valign: "top", margin: 0, isTextBox: true });
    const r = fitImage(slide, s.img, { x: 6.6, y: TOP, w: 6.13, h: 4.65 }, s.title);
    if (s.caption) caption(slide, s.caption, 6.6, r.y + r.h + 0.12, 6.13);
    return slide;
  },
  "figure-wide"(s) {
    const slide = content(s);
    const r = fitImage(slide, s.img, { x: M, y: TOP, w: CW, h: 4.45 }, s.title);
    card(slide, M + 0.6, r.y + r.h + 0.2, CW - 1.2, 0.85, C.background2, "caption-card");
    slide.addText(s.caption, { x: M + 0.8, y: r.y + r.h + 0.2, w: CW - 1.6, h: 0.85, fontSize: 15, color: C.text2, valign: "middle", margin: 0, isTextBox: true });
    return slide;
  },
  cards(s) {
    const slide = content(s);
    const n = s.items.length, cols = s.cols, rows = Math.ceil(n / cols), gap = 0.3;
    const cw = (CW - (cols - 1) * gap) / cols;
    const ch = rows === 1 ? 2.9 : 2.45;
    const y0 = rows === 1 ? TOP + 0.75 : TOP + 0.1;
    const tsize = rows === 1 ? 18 : 16;
    const colors = [C.accent1, C.accent2, C.accent3, C.accent4];
    s.items.forEach((it, i) => {
      const x = M + (i % cols) * (cw + gap), y = y0 + Math.floor(i / cols) * (ch + gap);
      card(slide, x, y, cw, ch, C.background2, `card-${i + 1}`);
      numCircle(slide, x + 0.3, y + 0.3, i + 1, colors[i % 4]);
      slide.addText(it.h, { x: x + 0.95, y: y + 0.25, w: cw - 1.15, h: 0.6, fontSize: 20, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true });
      slide.addText(it.t, { x: x + 0.3, y: y + 1.05, w: cw - 0.6, h: ch - 1.25, fontSize: tsize, color: C.text1, valign: "top", margin: 0, isTextBox: true });
    });
    return slide;
  },
  code(s) {
    const slide = content(s);
    const maxLen = Math.max(...s.code.map((l) => l.length));
    const pt = Math.max(12, Math.min(16, Math.floor((7.15 * 72) / (0.6 * maxLen))));
    const chh = Math.min(5.15, Math.max(3.4, s.code.length * (pt / 72) * 1.45 + 0.7));
    card(slide, M, TOP, 7.75, chh, C.text1, "code-card");
    slide.addText(s.code.map((l, i) => ({ text: l === "" ? " " : l, options: { breakLine: i < s.code.length - 1 } })), {
      x: M + 0.3, y: TOP + 0.25, w: 7.2, h: chh - 0.5, fontFace: "Courier New", fontSize: pt, color: C.background2, valign: "top", margin: 0, paraSpaceAfter: 4, isTextBox: true,
    });
    const x = 8.65, w = W - M - x;
    const bh = 1.45;
    s.bullets.forEach((b, i) => {
      const y = TOP + i * (bh + 0.25);
      card(slide, x, y, w, bh, C.background2, `note-${i + 1}`);
      numCircle(slide, x + 0.2, y + 0.2, i + 1, [C.accent1, C.accent2, C.accent3][i % 3], 0.42);
      slide.addText(b, { x: x + 0.75, y: y + 0.15, w: w - 0.95, h: bh - 0.3, fontSize: 15, color: C.text1, valign: "top", margin: 0, isTextBox: true });
    });
    return slide;
  },
  formula(s) {
    const slide = content(s);
    card(slide, M, TOP, CW, 1.25, C.text2, "formula-band");
    const pt = Math.max(16, Math.min(28, Math.floor((11.4 * 72) / (0.5 * s.formula.length))));
    slide.addText(s.formula, { x: M + 0.3, y: TOP, w: CW - 0.6, h: 1.25, fontFace: "Cambria", fontSize: pt, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true });
    const gap = 0.3, cw = (CW - gap) / 2, ch = 1.6;
    s.bullets.forEach((b, i) => {
      const x = M + (i % 2) * (cw + gap), y = TOP + 1.55 + Math.floor(i / 2) * (ch + gap);
      card(slide, x, y, cw, ch, C.background2, `point-${i + 1}`);
      numCircle(slide, x + 0.25, y + 0.25, i + 1, [C.accent1, C.accent2, C.accent3, C.accent4][i % 4], 0.45);
      slide.addText(b, { x: x + 0.9, y: y + 0.2, w: cw - 1.1, h: ch - 0.4, fontSize: 16, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
    });
    return slide;
  },
  table(s) {
    const slide = content(s);
    const hdr = s.header.map((h) => ({ text: h, options: { bold: true, color: C.background1, fill: { color: C.text2 }, fontSize: 16 } }));
    const rows = s.rows.map((r, i) => r.map((c, j) => ({ text: c, options: { fontSize: 15, color: C.text1, bold: j === 0, fill: { color: i % 2 === 0 ? C.background2 : C.background1 } } })));
    const ncol = s.header.length;
    const colW = ncol === 3 ? [3.0, 5.6, 3.53] : [3.1, 2.0, 4.3, 2.73];
    const rh = Math.min(0.75, 4.9 / (s.rows.length + 1));
    slide.addTable([hdr, ...rows], { x: M, y: TOP + 0.15, w: CW, colW, rowH: rh, margin: [4, 8, 4, 8], valign: "middle", border: { type: "solid", pt: 0.5, color: HEX.accent5 } });
    return slide;
  },
  compare(s) {
    const slide = content(s);
    const gap = 0.4, cw = (CW - gap) / 2, ch = 4.9;
    [[s.left, C.background2, C.accent1, "✓"], [s.right, "FBEAD2", C.accent3, "!"]].forEach(([col, fill, badge, sym], k) => {
      const x = M + k * (cw + gap), y = TOP + 0.1;
      card(slide, x, y, cw, ch, fill, k ? "right-column" : "left-column");
      slide.addShape(pres.shapes.OVAL, { x: x + 0.35, y: y + 0.35, w: 0.6, h: 0.6, fill: { color: badge }, line: { color: badge, width: 0 }, objectName: "column-badge" });
      slide.addText(sym, { x: x + 0.35, y: y + 0.35, w: 0.6, h: 0.6, fontSize: 20, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true });
      slide.addText(col.h, { x: x + 1.15, y: y + 0.3, w: cw - 1.4, h: 0.7, fontSize: 22, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true });
      slide.addText(bulletRuns(col.items, 17), { x: x + 0.4, y: y + 1.3, w: cw - 0.8, h: ch - 1.6, valign: "top", margin: 0, isTextBox: true });
    });
    return slide;
  },
  "chart-grid"(s) {
    const slide = content(s);
    slide.addText(bulletRuns(s.bullets), { x: M, y: TOP + 0.1, w: 5.7, h: 4.9, valign: "top", margin: 0, isTextBox: true });
    const ds = [1, 2, 3, 4, 5, 6, 7];
    slide.addChart(pres.charts.LINE, [{ name: "cells", labels: ds.map((d) => `d=${d}`), values: ds.map((d) => Math.pow(100, d)) }], {
      x: 6.6, y: TOP, w: 6.13, h: 5.0,
      showTitle: true, title: "Grid cells with 100 cells per axis", titleFontSize: 14, titleColor: HEX.dk2, titleFontFace: "+mn-lt",
      valAxisLogScaleBase: 10, valAxisLabelFormatCode: "0E+0", valAxisMinVal: 1, valAxisMaxVal: 1e14,
      chartColors: [HEX.accent3], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 8,
      catAxisLabelColor: HEX.dk2, valAxisLabelColor: HEX.dk2, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
      catAxisLabelFontSize: 12, valAxisLabelFontSize: 12,
      valGridLine: { color: "D5DEE3", size: 0.75 }, catGridLine: { style: "none" }, showLegend: false,
    });
    return slide;
  },
  "chart-informed"(s) {
    const slide = content(s);
    slide.addText(bulletRuns(s.bullets, 16), { x: M, y: TOP + 0.1, w: 5.5, h: 4.9, valign: "top", margin: 0, isTextBox: true });
    const data = JSON.parse(fs.readFileSync(path.join(HERE, "../assets/figures/informed_probability.json"), "utf8"));
    const labels = [2, 3, 4, 5, 6, 7, 8, 9, 10].map((d) => `d=${d}`);
    slide.addChart(pres.charts.LINE, ["1.5", "1.2", "1.05"].map((k) => ({ name: `c_best/c_min = ${k}`, labels, values: data[k] })), {
      x: 6.4, y: TOP, w: 6.33, h: 5.1,
      showTitle: true, title: "P(uniform sample in informed set), domain [-1,1]^d", titleFontSize: 14, titleColor: HEX.dk2, titleFontFace: "+mn-lt",
      valAxisLogScaleBase: 10, valAxisLabelFormatCode: "0E+0", valAxisMinVal: 1e-11, valAxisMaxVal: 1,
      chartColors: [HEX.accent1, HEX.accent2, HEX.accent3], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 7,
      catAxisLabelColor: HEX.dk2, valAxisLabelColor: HEX.dk2, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
      catAxisLabelFontSize: 12, valAxisLabelFontSize: 12,
      valGridLine: { color: "D5DEE3", size: 0.75 }, catGridLine: { style: "none" },
      showLegend: true, legendPos: "b", legendFontSize: 12, legendFontFace: "+mn-lt", legendColor: HEX.dk2,
    });
    return slide;
  },
  refs(s) {
    const slide = content(s);
    const w1 = 6.4;
    const step = Math.min(1.25, 5.0 / s.summary.length), ch = step - 0.18;
    s.summary.forEach((t, i) => {
      const y = TOP + i * step;
      card(slide, M, y, w1, ch, C.background2, `summary-${i + 1}`);
      numCircle(slide, M + 0.25, y + (ch - 0.5) / 2, i + 1, [C.accent1, C.accent2, C.accent3, C.accent4, C.text2][i % 5], 0.5);
      slide.addText(t, { x: M + 0.95, y, w: w1 - 1.15, h: ch, fontSize: 16, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
    });
    const x = M + w1 + 0.4, w = CW - w1 - 0.4;
    card(slide, x, TOP, w, 4.8, C.text2, "references-card");
    slide.addText("Key references", { x: x + 0.35, y: TOP + 0.25, w: w - 0.7, h: 0.5, fontSize: 20, bold: true, color: C.accent2, margin: 0, isTextBox: true });
    slide.addText(bulletRuns(s.refs, 14).map((r) => ({ ...r, options: { ...r.options, color: C.background1 } })), { x: x + 0.35, y: TOP + 0.95, w: w - 0.7, h: 3.7, valign: "top", margin: 0, isTextBox: true });
    return slide;
  },
};

// ---------------------------------------------------------------- build
let lastPart = null;
SLIDES.forEach((s, i) => {
  if (s.part !== lastPart) { pres.addSection({ title: s.part }); lastPart = s.part; }
  const b = builders[s.kind];
  if (!b) throw new Error(`unknown kind ${s.kind} on slide ${i + 1}`);
  const slide = b(s);
  slide.addNotes(s.notes);
});

// transcript (markdown) — same text as the speaker notes
function speaker(n) { return n <= 30 ? "Nguyen Nhat Tan" : "Hoang Phi Hong"; }
let md = "# Transcript — Sampling-Based Motion Planning (Topic 1)\n\n";
const words = SLIDES.reduce((a, s) => a + s.notes.split(/\s+/).length, 0);
md += `Read along with \`Topic1_Sampling_Based_Planning_Animated.pptx\`. The same text is in each slide's speaker notes.\n\n`;
md += `Total: ${SLIDES.length} slides, ${words} words ≈ ${Math.round(words / 150)} minutes at 150 words/min.\n`;
md += "Speakers: **Nguyen Nhat Tan** slides 1–30 (Foundations + PRM) · **Hoang Phi Hong** slides 31–" + SLIDES.length + " (RRT family).\n\n";
SLIDES.forEach((s, i) => {
  const n = i + 1;
  if (n === 1 || speaker(n) !== speaker(n - 1)) md += `\n## ${speaker(n)}\n\n`;
  md += `### Slide ${n} — ${s.title}\n\n${s.notes}\n\n`;
});
fs.writeFileSync(path.join(HERE, "Transcript.md"), md);
fs.writeFileSync(path.join(HERE, "transcript.json"), JSON.stringify(SLIDES.map((s, i) => ({ n: i + 1, title: s.title, speaker: speaker(i + 1), notes: s.notes })), null, 1));

(async () => {
  await pres.writeFile({ fileName: OUT_PPTX });
  if (SKILL) {
    const { applyTheme } = require(path.join(SKILL, "scripts", "apply_theme.js"));
    await applyTheme(OUT_PPTX, THEME);
  }
  console.log(`wrote ${OUT_PPTX} (${SLIDES.length} slides, ${words} transcript words)`);
})();
