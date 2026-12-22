// Build the deck + transcript.json from slides/content.js
//   NODE_PATH=<folder with pptxgenjs>/node_modules PPTX_SKILL_DIR=<pptx skill> node slides/build_deck.js
//   then: python slides/animate.py   (animations, notes header, Transcript.md)
//
// Text markup in content.js: x_{sub}  x^{sup}  **bold**   (display maths: images from slides/make_math.py)
// Every shape gets an objectName "b<k>-..." : block k fades in on the k-th click group (b0 = static,
// b1 = visible from the start). A bullet list named "para-box" builds paragraph by paragraph.
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const HERE = __dirname;
const SLIDES = require("./content.js");
const OUT_PPTX = path.join(HERE, "Topic1_Slides.pptx");
const SKILL = process.env.PPTX_SKILL_DIR;
const N = SLIDES.length;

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
const PARTS = ["Foundations", "PRM", "RRT family", "Informed", "Results"];
const SPEAKER = (s) => (["Foundations", "PRM"].includes(s.part) ? "Nguyen Nhat Tan" : "Hoang Phi Hong");

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Sampling-Based Motion Planning";
pres.subject = "Advanced Algorithms course project, Topic 1";
const C = pres.SchemeColor;

const W = 13.333, M = 0.6, CW = W - 2 * M; // content width 12.133
const TOP = 1.35, BOT = 6.55;
const FIG = (n) => path.join(HERE, "..", "assets", "figures", n);
const MATH = (n, ink) => path.join(HERE, "..", "assets", "math", `${n}_${ink}.png`);

// ---------------------------------------------------------------- layouts
pres.defineSlideMaster({
  title: "TITLE",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 1.9, w: 7.8, h: 1.8, fontSize: 42, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "sub", type: "body", x: M, y: 3.85, w: 7.8, h: 0.9, fontSize: 22, color: C.accent2, valign: "top", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "meta", type: "body", x: M, y: 5.55, w: 7.8, h: 1.2, fontSize: 14, color: C.background2, valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "SECTION",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "num", type: "body", x: M, y: 1.4, w: 3, h: 1.4, fontSize: 72, bold: true, color: C.accent2, fontFace: THEME.headFontFace, margin: 0 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: M, y: 2.9, w: 7.4, h: 1.5, fontSize: 40, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "top", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "sub", type: "body", x: M, y: 4.5, w: 7.4, h: 1.0, fontSize: 20, color: C.background2, valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.3, w: CW - 1.0, h: 0.85, fontSize: 30, bold: true, color: C.text2, fontFace: THEME.headFontFace, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { image: { path: FIG("hcmut_logo.png"), x: W - M - 0.62, y: 0.33, w: 0.62, h: 0.626 } },
    { line: { x: M, y: 6.92, w: CW, h: 0, line: { color: "D5DEE3", width: 0.75 } } },
  ],
});
pres.defineSlideMaster({
  title: "DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.3, w: CW - 1.0, h: 0.85, fontSize: 30, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
});

// ---------------------------------------------------------------- rich text
// x_{sub}, x^{sup}, **bold**  ->  pptxgenjs runs
function rich(str, base = {}) {
  const out = [];
  let buf = "";
  const push = (t, o = {}) => { if (t) out.push({ text: t, options: { ...base, ...o } }); };
  for (let i = 0; i < str.length;) {
    const c = str[i];
    if ((c === "_" || c === "^") && str[i + 1] === "{") {
      push(buf); buf = "";
      const j = str.indexOf("}", i + 2);
      push(str.slice(i + 2, j), c === "_" ? { subscript: true } : { superscript: true });
      i = j + 1;
    } else if (c === "*" && str[i + 1] === "*") {
      push(buf); buf = "";
      const j = str.indexOf("**", i + 2);
      push(str.slice(i + 2, j), { bold: true });
      i = j + 2;
    } else { buf += c; i++; }
  }
  push(buf);
  return out.length ? out : [{ text: " ", options: { ...base } }];
}
function bulletRuns(items, size = 17, color = C.text1) {
  const out = [];
  items.forEach((t, i) => {
    const runs = rich(t, { fontSize: size, color });
    runs[0].options.bullet = { indent: 18 };
    runs[0].options.paraSpaceAfter = 10;
    if (i < items.length - 1) runs[runs.length - 1].options.breakLine = true;
    out.push(...runs);
  });
  return out;
}

// ---------------------------------------------------------------- drawing context
// g.at(k) selects block k; every add* names the shape "b<k>-<i>" so animate.py can group it.
function ctx(slide) {
  let k = 0, i = 0;
  const nm = (o) => ({ ...o, objectName: o.objectName || `b${k}-${++i}` });
  return {
    slide,
    at(n) { k = n; return this; },
    text(t, o) { slide.addText(typeof t === "string" ? rich(t, {}) : t, nm({ isTextBox: true, margin: 0, ...o })); },
    shape(type, o) { slide.addShape(type, nm(o)); },
    image(o) { slide.addImage(nm(o)); },
    card(x, y, w, h, fill, line) {
      slide.addShape(pres.shapes.ROUNDED_RECTANGLE, nm({ x, y, w, h, rectRadius: 0.1, fill: { color: fill }, line: { color: line || fill, width: line ? 1 : 0 } }));
    },
    badge(x, y, n, color, d = 0.5) {
      slide.addShape(pres.shapes.OVAL, nm({ x, y, w: d, h: d, fill: { color }, line: { color, width: 0 } }));
      slide.addText(String(n), nm({ x, y, w: d, h: d, fontSize: d > 0.45 ? 16 : 14, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true }));
    },
    fit(file, box, o = {}) {
      const b = fs.readFileSync(file);
      const ar = b.readUInt32BE(16) / b.readUInt32BE(20);
      let w = box.w, h = box.w / ar;
      if (h > box.h) { h = box.h; w = h * ar; }
      const x = box.align === "left" ? box.x : box.x + (box.w - w) / 2;
      const y = box.valign === "top" ? box.y : box.y + (box.h - h) / 2;
      slide.addImage(nm({ path: file, x, y, w, h, altText: o.alt || path.basename(file) }));
      return { x, y, w, h };
    },
  };
}
// math image at a fixed height (inches), centred in a box
function mathImg(g, name, ink, box, hmax) {
  return g.fit(MATH(name, ink), { ...box, h: Math.min(box.h, hmax || box.h) , y: box.y + (box.h - Math.min(box.h, hmax || box.h)) / 2 }, { alt: name });
}
function caption(g, text, x, y, w) {
  g.text(text, { x, y, w, h: 0.4, fontSize: 12, italic: true, color: C.accent6, align: "center", valign: "top" });
}
// big number + label (ML-deck style stat callout)
function stat(g, x, y, w, s, h = 1.25) {
  const col = s.color || C.accent3;
  const lift = /_\{/.test(s.v) ? 0.14 : 0; // a subscript hangs below the baseline: keep it off the label
  g.text(rich(s.v, { fontFace: THEME.headFontFace, fontSize: s.size || 38, bold: true, color: col }), { x, y: y - lift, w, h: 0.75, valign: "bottom" });
  g.text(rich(s.l, { fontSize: 14, bold: true, color: C.text2 }), { x, y: y + 0.78, w, h: 0.32, valign: "top" });
  if (s.sub) g.text(rich(s.sub, { fontSize: 12, color: C.accent6 }), { x, y: y + 1.08, w, h: h - 1.08, valign: "top" });
}
function chips(g, x, y, w, items, label, dark) {
  let cx = x;
  if (label) {
    g.text(label, { x, y, w: 1.6, h: 0.36, fontSize: 11, bold: true, color: dark ? C.accent2 : C.accent1, charSpacing: 1, valign: "middle" });
    cx += 1.65;
  }
  items.forEach((t) => {
    const tw = Math.min(w - (cx - x), 0.16 + t.length * 0.085);
    g.card(cx, y, tw, 0.36, dark ? "16505F" : HEX.lt2, dark ? "3E6F7C" : undefined);
    g.text(rich(t, { fontSize: 11, color: dark ? C.background1 : C.text2 }), { x: cx, y, w: tw, h: 0.36, align: "center", valign: "middle" });
    cx += tw + 0.12;
  });
}
function frame(g, s, n) {
  // navigation bar, source line, page counter (static)
  g.at(0);
  const runs = [];
  PARTS.forEach((p, i) => {
    const cur = p === s.part;
    runs.push({ text: p, options: { fontSize: 10, color: cur ? C.text2 : C.accent5, bold: cur, underline: cur ? { style: "sng" } : undefined } });
    if (i < PARTS.length - 1) runs.push({ text: "  ›  ", options: { fontSize: 10, color: C.accent5 } });
  });
  g.text(runs, { x: M, y: 7.0, w: 8, h: 0.3, valign: "middle", objectName: "b0-nav" });
  g.text(`${String(n).padStart(2, "0")} / ${N}`, { x: W - M - 1.2, y: 7.0, w: 1.2, h: 0.3, fontSize: 10, color: C.accent5, align: "right", valign: "middle", objectName: "b0-page" });
  if (s.src) {
    g.text([{ text: "Source  ", options: { bold: true, fontSize: 9, color: C.accent6 } }, ...rich(s.src, { fontSize: 9, color: C.accent6 })],
      { x: M, y: 6.6, w: CW, h: 0.28, valign: "middle", objectName: "b0-src" });
  }
}
function content(s, n, master = "CONTENT") {
  const slide = pres.addSlide({ masterName: master, sectionTitle: s.part });
  slide.addText(rich(s.title, {}), { placeholder: "title" });
  const g = ctx(slide);
  if (master === "CONTENT") frame(g, s, n);
  return g;
}

// ---------------------------------------------------------------- native charts
const AX = {
  catAxisLabelColor: HEX.dk2, valAxisLabelColor: HEX.dk2, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 12, valAxisLabelFontSize: 12, valGridLine: { color: "D5DEE3", size: 0.75 }, catGridLine: { style: "none" },
  titleColor: HEX.dk2, titleFontFace: "+mn-lt", titleFontSize: 14, legendFontFace: "+mn-lt", legendFontSize: 12, legendColor: HEX.dk2,
  valAxisTitleColor: HEX.dk2, valAxisTitleFontFace: "+mn-lt", valAxisTitleFontSize: 12,
  catAxisTitleColor: HEX.dk2, catAxisTitleFontFace: "+mn-lt", catAxisTitleFontSize: 12,
};
const PL_COLORS = ["8A9BA8", "5B8E7D", "F2A541", "C8553D", "0B3C49"]; // OMPL, ours, RRT, RRT*, Informed
const CHARTS = {
  grid(g, box) {
    const ds = [1, 2, 3, 4, 5, 6, 7];
    g.slide.addChart(pres.charts.LINE, [{ name: "cells", labels: ds.map((d) => `d=${d}`), values: ds.map((d) => Math.pow(100, d)) }], {
      ...box, ...AX, showTitle: true, title: "Grid cells with 100 cells per axis",
      valAxisLogScaleBase: 10, valAxisLabelFormatCode: "0E+0", valAxisMinVal: 1, valAxisMaxVal: 1e14,
      chartColors: [HEX.accent3], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 8, showLegend: false,
    });
  },
  informed(g, box) {
    const data = JSON.parse(fs.readFileSync(FIG("informed_probability.json"), "utf8"));
    const labels = [2, 3, 4, 5, 6, 7, 8, 9, 10].map((d) => `d=${d}`);
    g.slide.addChart(pres.charts.LINE, ["1.5", "1.2", "1.05"].map((k) => ({ name: `c_best = ${k} · c_min`, labels, values: data[k] })), {
      ...box, ...AX, showTitle: true, title: "P(uniform sample lands in the informed set)",
      valAxisLogScaleBase: 10, valAxisLabelFormatCode: "0E+0", valAxisMinVal: 1e-11, valAxisMaxVal: 1,
      chartColors: [HEX.accent1, HEX.accent2, HEX.accent3], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 7,
      showLegend: true, legendPos: "b",
    });
  },
  nn(g, box) {
    const mb = JSON.parse(fs.readFileSync(path.join(HERE, "..", "topic1-sbp", "results", "E2", "nn_microbench.json"), "utf8"));
    const ns = [...new Set(mb.map((r) => r.n))].sort((a, b) => a - b);
    const lab = ns.map((n) => (n >= 1e6 ? `${n / 1e6}M` : `${n / 1e3}k`));
    const ser = [["kdtree", 2, "kd-tree, d=2"], ["kdtree", 4, "kd-tree, d=4"], ["brute", 2, "brute force, d=2"], ["brute", 4, "brute force, d=4"]]
      .map(([nn, d, name]) => ({ name, labels: lab, values: ns.map((n) => mb.find((r) => r.nn === nn && r.d === d && r.n === n).nearest_us) }));
    g.slide.addChart(pres.charts.LINE, ser, {
      ...box, ...AX, showTitle: true, title: "Nearest-neighbour query time [µs] vs tree size n",
      valAxisLogScaleBase: 10, valAxisMinVal: 1, valAxisMaxVal: 10000, valAxisLabelFormatCode: "#,##0",
      chartColors: [HEX.accent1, HEX.dk2, HEX.accent2, HEX.accent3], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 7,
      showLegend: true, legendPos: "b",
    });
  },
  success(g, box) {
    const pl = ["RRT-Connect (OMPL)", "RRT-Connect (ours)", "RRT", "RRT*", "Informed RRT*"];
    const v = [[100, 100, 100], [100, 98, 94], [100, 92, 84], [98, 86, 80], [98, 82, 80]];
    g.slide.addChart(pres.charts.BAR, pl.map((p, i) => ({ name: p, labels: ["d = 2", "d = 3", "d = 4"], values: v[i] })), {
      ...box, ...AX, barDir: "col", barGrouping: "clustered", barGapWidthPct: 60,
      showTitle: true, title: "C2 narrow passage: runs solved within the budget [%]",
      valAxisMinVal: 50, valAxisMaxVal: 100, valAxisMajorUnit: 10, chartColors: PL_COLORS,
      showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 10, dataLabelColor: HEX.dk2, dataLabelFontFace: "+mn-lt",
      showLegend: true, legendPos: "b",
    });
  },
  profile(g, box) {
    const rows = [["RRT*, d=2", 22, 19, 32, 26], ["RRT*, d=3", 19, 23, 37, 21], ["RRT*, d=4", 16, 27, 41, 17],
      ["Informed, d=2", 19, 14, 40, 27], ["Informed, d=3", 12, 10, 53, 24], ["Informed, d=4", 33, 9, 32, 27]];
    const names = ["collision checking", "nearest", "near (radius)", "sampling, rewiring, other"];
    g.slide.addChart(pres.charts.BAR, names.map((nmx, j) => ({ name: nmx, labels: rows.map((r) => r[0]), values: rows.map((r) => r[j + 1]) })), {
      ...box, ...AX, barDir: "bar", barGrouping: "percentStacked", barGapWidthPct: 45, catAxisOrientation: "maxMin",
      showTitle: true, title: "Share of run time [%] · C1 clutter, 50 runs each",
      chartColors: [HEX.accent5, HEX.accent1, HEX.dk2, "D5DEE3"],
      showValue: true, dataLabelPosition: "ctr", dataLabelFontSize: 11, dataLabelColor: "FFFFFF", dataLabelFontFace: "+mn-lt", valAxisHidden: true,
      showLegend: true, legendPos: "b",
    });
  },
  ablation(g, box) {
    const v = [["default", 1.002], ["(a) uniform sampling (= RRT*)", 1.172], ["(b) rejection sampling", 1.006], ["(c) no pruning", 1.001],
      ["(d) γ × 0.5", 2.154], ["(d) γ × 2", 1.002], ["(e) k-nearest", 1.048], ["(f) η × 0.25", 1.009], ["(g) discrete CC", 1.001], ["(h) brute-force NN", 1.001]];
    g.slide.addChart(pres.charts.BAR, [{ name: "cost / c*", labels: v.map((r) => r[0]), values: v.map((r) => r[1]) }], {
      ...box, ...AX, barDir: "bar", catAxisOrientation: "maxMin", barGapWidthPct: 40,
      showTitle: true, title: "Informed RRT* variants · C1 clutter, d = 4 · median cost / c* after 10 s",
      valAxisMinVal: 0.9, valAxisMaxVal: 2.3, valAxisMajorUnit: 0.2, valAxisLabelFormatCode: "0.0",
      chartColors: [HEX.accent1], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", dataLabelFontSize: 11,
      dataLabelColor: HEX.dk2, dataLabelFontFace: "+mn-lt", showLegend: false, catAxisLabelFontSize: 12,
    });
  },
};
function visual(g, v, box) {
  if (v.img) {
    const r = g.fit(FIG(v.img), box, { alt: v.alt });
    if (v.caption) caption(g, v.caption, box.x, r.y + r.h + 0.08, box.w);
    return r;
  }
  CHARTS[v.chart](g, box);
  return box;
}

// ---------------------------------------------------------------- slide kinds
const builders = {
  title(s) {
    const slide = pres.addSlide({ masterName: "TITLE", sectionTitle: s.part });
    slide.addText(s.title, { placeholder: "title" });
    slide.addText(s.subtitle, { placeholder: "sub" });
    slide.addText(s.meta, { placeholder: "meta" });
    const g = ctx(slide);
    g.text("Ho Chi Minh City University of Technology · Faculty of Computer Science and Engineering", { x: M, y: 0.55, w: 9, h: 0.35, fontSize: 13, bold: true, color: C.background1 });
    g.card(W - M - 0.95, 0.4, 0.95, 0.95, C.background1);
    g.fit(FIG("hcmut_logo.png"), { x: W - M - 0.87, y: 0.47, w: 0.8, h: 0.8 });
    g.card(8.85, 1.75, 3.9, 3.9, C.background1);
    g.fit(FIG("informed_ellipse.png"), { x: 8.95, y: 1.85, w: 3.7, h: 3.7 });
    return g;
  },
  section(s) {
    const slide = pres.addSlide({ masterName: "SECTION", sectionTitle: s.part });
    slide.addText(s.num, { placeholder: "num" });
    slide.addText(s.title, { placeholder: "title" });
    slide.addText(rich(s.subtitle, {}), { placeholder: "sub" });
    const g = ctx(slide);
    const box = { x: 8.35, y: 1.5, w: 4.4, h: 4.0 };
    g.card(box.x - 0.15, box.y - 0.15, box.w + 0.3, box.h + 0.3, C.background1);
    g.fit(FIG(s.img), box);
    return g;
  },
  figure(s, n) {
    const g = content(s, n);
    let y = TOP + 0.1;
    if (s.math) {
      g.card(M, y, 5.9, 0.8, C.background2);
      mathImg(g, s.math, "dark", { x: M + 0.2, y: y + 0.1, w: 5.5, h: 0.6 });
      y += 1.05;
    }
    g.at(1).text(bulletRuns(s.bullets, s.size || 17), { x: M, y, w: 5.9, h: 5.0 - (y - TOP), valign: "top", objectName: "para-box" });
    g.at(0);
    visual(g, { img: s.img, caption: s.caption }, { x: 6.75, y: TOP, w: 5.98, h: s.caption ? 4.75 : 5.1 });
    return g;
  },
  "figure-wide"(s, n) {
    const g = content(s, n);
    const hasStats = s.stats && s.stats.length;
    const r = g.at(1).fit(FIG(s.img), { x: M, y: TOP, w: CW, h: hasStats ? 3.0 : 4.3, valign: "top" });
    let y = r.y + r.h + 0.12;
    g.at(2).card(M, y, CW, 0.62, C.background2);
    g.text(rich(s.caption, { fontSize: 14, color: C.text2 }), { x: M + 0.25, y, w: CW - 0.5, h: 0.62, valign: "middle" });
    if (hasStats) {
      const w = CW / s.stats.length;
      s.stats.forEach((st, i) => { g.at(3); stat(g, M + i * w, y + 0.62, w - 0.3, { size: 34, ...st }, 1.3); });
    }
    return g;
  },
  cards(s, n) {
    const g = content(s, n);
    const k = s.items.length, cols = s.cols, rows = Math.ceil(k / cols), gap = 0.3;
    const cw = (CW - (cols - 1) * gap) / cols;
    const ch = rows === 1 ? 2.9 : 2.3;
    const y0 = rows === 1 ? TOP + 0.6 : TOP + 0.15;
    const colors = [C.accent1, C.accent2, C.accent3, C.accent4];
    s.items.forEach((it, i) => {
      const x = M + (i % cols) * (cw + gap), y = y0 + Math.floor(i / cols) * (ch + gap);
      g.at(i + 1).card(x, y, cw, ch, C.background2);
      g.badge(x + 0.3, y + 0.3, i + 1, colors[i % 4]);
      g.text(rich(it.h, { fontSize: 20, bold: true, color: C.text2 }), { x: x + 0.95, y: y + 0.25, w: cw - 1.15, h: 0.6, valign: "middle" });
      g.text(rich(it.t, { fontSize: rows === 1 ? 17 : 16, color: C.text1 }), { x: x + 0.3, y: y + 1.0, w: cw - 0.6, h: ch - 1.2, valign: "top" });
    });
    return g;
  },
  stats(s, n) {
    // three or four big numbers on cards, plus an optional takeaway band
    const g = content(s, n);
    const k = s.items.length, gap = 0.3, cw = (CW - (k - 1) * gap) / k, ch = 3.2;
    const colors = [C.accent1, C.accent2, C.accent3, C.accent4];
    s.items.forEach((it, i) => {
      const x = M + i * (cw + gap), y = TOP + 0.25;
      g.at(i + 1).card(x, y, cw, ch, C.background2);
      g.text(rich(it.h, { fontSize: 18, bold: true, color: C.text2 }), { x: x + 0.3, y: y + 0.25, w: cw - 0.6, h: 0.45 });
      g.text(rich(it.v, { fontFace: THEME.headFontFace, fontSize: 40, bold: true, color: colors[i % 4] }), { x: x + 0.3, y: y + (/_\{/.test(it.v) ? 0.65 : 0.75), w: cw - 0.6, h: 0.9, valign: "middle" });
      g.text(rich(it.t, { fontSize: 15, color: C.text1 }), { x: x + 0.3, y: y + 1.7, w: cw - 0.6, h: ch - 1.85, valign: "top" });
    });
    if (s.band) {
      g.at(k).card(M, TOP + 3.75, CW, 0.95, C.text2);
      g.text(rich(s.band, { fontSize: 17, color: C.background1 }), { x: M + 0.35, y: TOP + 3.75, w: CW - 0.7, h: 0.95, valign: "middle" });
    }
    return g;
  },
  code(s, n) {
    const g = content(s, n);
    const maxLen = Math.max(...s.code.map((l) => l.length));
    const pt = Math.max(12, Math.min(16, Math.floor((7.15 * 72) / (0.6 * maxLen))));
    const chh = Math.min(5.1, Math.max(3.4, s.code.length * (pt / 72) * 1.45 + 0.7));
    g.at(1).card(M, TOP + 0.1, 7.75, chh, C.text1);
    g.text(s.code.map((l, i) => ({ text: l === "" ? " " : l, options: { breakLine: i < s.code.length - 1 } })), {
      x: M + 0.3, y: TOP + 0.35, w: 7.2, h: chh - 0.5, fontFace: "Courier New", fontSize: pt, color: C.background2, valign: "top", paraSpaceAfter: 4,
    });
    const x = 8.65, w = W - M - x, bh = 1.45;
    s.bullets.forEach((b, i) => {
      const y = TOP + 0.1 + i * (bh + 0.22);
      g.at(i + 2).card(x, y, w, bh, C.background2);
      g.badge(x + 0.2, y + 0.2, i + 1, [C.accent1, C.accent2, C.accent3][i % 3], 0.42);
      g.text(rich(b, { fontSize: 15, color: C.text1 }), { x: x + 0.75, y: y + 0.15, w: w - 0.95, h: bh - 0.3, valign: "top" });
    });
    return g;
  },
  formula(s, n) {
    const g = content(s, n);
    g.at(1).card(M, TOP + 0.05, CW, 1.4, C.text2);
    mathImg(g, s.math, "light", { x: M + 0.4, y: TOP + 0.15, w: CW - 0.8, h: 1.2 }, s.mathH || 0.9);
    const gap = 0.3, cw = (CW - gap) / 2, ch = 1.55;
    s.bullets.forEach((b, i) => {
      const x = M + (i % 2) * (cw + gap), y = TOP + 1.75 + Math.floor(i / 2) * (ch + gap);
      g.at(i + 2).card(x, y, cw, ch, C.background2);
      g.badge(x + 0.25, y + (ch - 0.45) / 2, i + 1, [C.accent1, C.accent2, C.accent3, C.accent4][i % 4], 0.45);
      g.text(rich(b, { fontSize: 16, color: C.text1 }), { x: x + 0.9, y: y + 0.15, w: cw - 1.1, h: ch - 0.3, valign: "middle" });
    });
    return g;
  },
  table(s, n) {
    const g = content(s, n);
    const hl = s.hl || {};
    const fills = { good: "D7EEDC", bad: "FBE3D4", mid: "FFF4CC" };
    const hdr = s.header.map((h) => ({ text: rich(h, { bold: true, color: C.background1, fontSize: 15 }), options: { fill: { color: C.text2 } } }));
    const rows = s.rows.map((r, i) => r.map((c, j) => {
      const tag = hl[`${i},${j}`];
      return { text: rich(c, { fontSize: s.size || (s.rows.length <= 4 ? 17 : 15), color: C.text1, bold: j === 0 || !!tag }), options: { fill: { color: tag ? fills[tag] : (i % 2 === 0 ? HEX.lt2 : "FFFFFF") }, align: j > 0 && s.numeric ? "center" : "left" } };
    }));
    const tw = s.tableW || CW;
    const colW = s.colW || (s.header.length === 3 ? [3.0, 5.6, 3.53] : [3.1, 2.0, 4.3, 2.73]);
    const rh = Math.min(s.stats ? 0.62 : 0.8, (s.stats ? 4.6 : 4.9) / (s.rows.length + 1));
    g.slide.addTable([hdr, ...rows], { x: M, y: TOP + 0.15, w: tw, colW, rowH: rh, margin: [3, 8, 3, 8], valign: "middle", border: { type: "solid", pt: 0.5, color: "C9D4DA" }, objectName: "b1-table" });
    if (s.note) g.at(1).text(rich(s.note, { fontSize: 12, color: C.accent6 }), { x: M, y: TOP + 0.25 + rh * (s.rows.length + 1), w: tw, h: 0.6, valign: "top" });
    if (s.stats) {
      const x = M + tw + 0.4, w = W - M - x;
      s.stats.forEach((st, i) => { g.at(i + 2); stat(g, x, TOP + 0.05 + i * 1.65, w, st, 1.5); });
    }
    return g;
  },
  compare(s, n) {
    const g = content(s, n);
    const gap = 0.4, cw = (CW - gap) / 2;
    const lines = Math.max(...[s.left, s.right].map((c) => c.items.reduce((a, t) => a + Math.ceil(t.length / 42), 0)));
    const ch = Math.min(4.85, 1.75 + lines * 0.52);
    const styles = { pros: [[HEX.lt2, C.accent1, "✓"], ["FBEAD2", C.accent3, "!"]],
      cons: [["FBEAD2", C.accent3, "✗"], [HEX.lt2, C.accent1, "✓"]],
      neutral: [[HEX.lt2, C.accent1, "1"], [HEX.lt2, C.accent2, "2"]] }[s.style || "pros"];
    if (s.band) {
      g.at(3).card(M, TOP + 0.35 + ch, CW, 0.9, C.text2);
      g.text(rich(s.band, { fontSize: 17, color: C.background1 }), { x: M + 0.35, y: TOP + 0.35 + ch, w: CW - 0.7, h: 0.9, valign: "middle" });
    }
    [[s.left, ...styles[0]], [s.right, ...styles[1]]].forEach(([col, fill, badge, sym], k) => {
      const x = M + k * (cw + gap), y = TOP + 0.15;
      g.at(k + 1).card(x, y, cw, ch, fill);
      g.shape(pres.shapes.OVAL, { x: x + 0.35, y: y + 0.35, w: 0.6, h: 0.6, fill: { color: badge }, line: { color: badge, width: 0 } });
      g.text(sym, { x: x + 0.35, y: y + 0.35, w: 0.6, h: 0.6, fontSize: 20, bold: true, color: C.background1, align: "center", valign: "middle" });
      g.text(rich(col.h, { fontSize: 22, bold: true, color: C.text2 }), { x: x + 1.15, y: y + 0.3, w: cw - 1.4, h: 0.7, valign: "middle" });
      g.text(bulletRuns(col.items, 17), { x: x + 0.4, y: y + 1.3, w: cw - 0.8, h: ch - 1.6, valign: "top" });
    });
    return g;
  },
  chart(s, n) {
    // bullets (or formula + bullets) left, native chart right, stat callouts under the bullets
    const g = content(s, n);
    let y = TOP + 0.1;
    if (s.math) {
      g.card(M, y, 5.6, 1.0, C.background2);
      mathImg(g, s.math, "dark", { x: M + 0.2, y: y + 0.08, w: 5.2, h: 0.84 });
      y += 1.2;
    }
    const bh = s.stats ? 2.0 : 4.9 - (y - TOP);
    g.at(1).text(bulletRuns(s.bullets, 16), { x: M, y, w: 5.6, h: bh, valign: "top" });
    g.at(0);
    CHARTS[s.chart](g, { x: 6.45, y: TOP, w: 6.28, h: 5.15 });
    if (s.stats) {
      const w = 5.6 / s.stats.length;
      s.stats.forEach((st, i) => { g.at(i + 2); stat(g, M + i * w, y + bh + 0.1, w - 0.2, { size: 32, ...st }, 1.5); });
    }
    return g;
  },
  result(s, n) {
    // the ML-deck results layout: one visual left, a column of big numbers right
    const g = content(s, n);
    const vw = s.visualW || 8.0;
    g.at(1);
    visual(g, s.visual, { x: M, y: TOP + 0.05, w: vw, h: s.note ? 4.55 : 5.1 });
    if (s.note) g.text(rich(s.note, { fontSize: 13, color: C.accent6 }), { x: M, y: TOP + 4.7, w: vw, h: 0.45, valign: "top" });
    const x = M + vw + 0.45, w = W - M - x;
    const step = Math.min(1.7, 5.15 / s.stats.length);
    s.stats.forEach((st, i) => {
      g.at(i + 2);
      g.shape(pres.shapes.LINE, { x, y: TOP + 0.05 + i * step, w, h: 0, line: { color: "D5DEE3", width: 1 } });
      stat(g, x, TOP + 0.1 + i * step, w, st, step - 0.1);
    });
    return g;
  },
  setup(s, n) {
    const g = content(s, n);
    g.at(1);
    const r = g.fit(FIG(s.img), { x: M, y: TOP, w: CW, h: 2.75 });
    const k = s.stats.length, w = CW / k;
    s.stats.forEach((st, i) => { g.at(2); stat(g, M + i * w, r.y + r.h + 0.05, w - 0.3, { size: 34, ...st }, 1.35); });
    g.at(3);
    chips(g, M, 6.1, CW, s.chips, "PROTOCOL");
    return g;
  },
  demo(s, n) {
    const g = content(s, n);
    g.at(1);
    g.card(M, TOP + 0.05, CW, 0.6, C.text2);
    g.text([{ text: "LIVE  ", options: { bold: true, color: C.accent2, fontSize: 14 } }, ...rich(s.command, { fontFace: "Courier New", fontSize: 15, color: C.background1 })],
      { x: M + 0.3, y: TOP + 0.05, w: CW - 0.6, h: 0.6, valign: "middle" });
    const r = g.fit(FIG(s.img), { x: M, y: TOP + 0.75, w: CW, h: 3.25, valign: "top" });
    const k = s.stats.length, w = CW / k;
    s.stats.forEach((st, i) => { g.at(2); stat(g, M + i * w + 0.15, r.y + r.h + 0.02, w - 0.3, { size: 32, ...st }, 1.15); });
    return g;
  },
  conclusion(s, n) {
    const g = content(s, n, "DARK");
    const k = s.items.length, gap = 0.25, cw = (CW - (k - 1) * gap) / k, ch = 3.3;
    s.items.forEach((it, i) => {
      const x = M + i * (cw + gap), y = TOP + 0.1;
      g.at(i + 1).card(x, y, cw, ch, "16505F", "3E6F7C");
      g.text(`0${i + 1}`, { x: x + 0.25, y: y + 0.2, w: 1, h: 0.45, fontFace: THEME.headFontFace, fontSize: 20, bold: true, color: C.accent2 });
      g.text(rich(it.h, { fontFace: THEME.headFontFace, fontSize: 18, bold: true, color: C.background1 }), { x: x + 0.25, y: y + 0.7, w: cw - 0.5, h: 0.85, valign: "top" });
      g.text(rich(it.t, { fontSize: 13.5, color: "CFE0E4" }), { x: x + 0.25, y: y + 1.6, w: cw - 0.5, h: ch - 1.75, valign: "top" });
    });
    g.at(k);
    chips(g, M, TOP + 3.65, CW, s.limits, "LIMITATIONS", true);
    s.lines.forEach(([label, text], i) => {
      g.text(label, { x: M, y: TOP + 4.25 + i * 0.42, w: 2.2, h: 0.36, fontSize: 11, bold: true, color: C.accent2, valign: "middle" });
      g.text(rich(text, { fontSize: 13, color: C.background1 }), { x: M + 2.3, y: TOP + 4.25 + i * 0.42, w: CW - 2.3, h: 0.36, valign: "middle" });
    });
    return g;
  },
  refs(s, n) {
    const g = content(s, n);
    const half = Math.ceil(s.refs.length / 2), cw = (CW - 0.5) / 2;
    [s.refs.slice(0, half), s.refs.slice(half)].forEach((col, k) => {
      const runs = [];
      col.forEach(([a, b], i) => {
        runs.push({ text: a, options: { fontSize: 13, color: C.text1, breakLine: true } });
        runs.push({ text: b, options: { fontSize: 12, color: C.accent1, paraSpaceAfter: 9, breakLine: i < col.length - 1 } });
      });
      g.at(0).text(runs, { x: M + k * (cw + 0.5), y: TOP + 0.1, w: cw, h: 4.9, valign: "top" });
    });
    return g;
  },
};

// ---------------------------------------------------------------- build
let lastPart = null;
SLIDES.forEach((s, i) => {
  if (s.part !== lastPart) { pres.addSection({ title: s.part }); lastPart = s.part; }
  const b = builders[s.kind];
  if (!b) throw new Error(`unknown kind ${s.kind} on slide ${i + 1}`);
  const g = b(s, i + 1);
  g.slide.addNotes(s.notes);
});

const words = SLIDES.reduce((a, s) => a + s.notes.split(/\s+/).length, 0);
fs.writeFileSync(path.join(HERE, "transcript.json"), JSON.stringify(SLIDES.map((s, i) => ({ n: i + 1, title: s.title.replace(/[_^]\{([^}]*)\}/g, "$1"), kind: s.kind, part: s.part, speaker: SPEAKER(s), notes: s.notes })), null, 1));

(async () => {
  await pres.writeFile({ fileName: OUT_PPTX });
  if (SKILL) {
    const { applyTheme } = require(path.join(SKILL, "scripts", "apply_theme.js"));
    await applyTheme(OUT_PPTX, THEME);
  }
  console.log(`wrote ${OUT_PPTX} (${SLIDES.length} slides, ${words} transcript words)`);
})();
