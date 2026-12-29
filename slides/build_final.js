// Team 21 final deck. node slides/build_final.js            -> slides/Team21_Final.pptx
//                    node slides/build_final.js --extended -> slides/Team21_Final_extended.pptx (+ evaluation, main results table, error analysis)
const pptxgen = require("pptxgenjs");
const path = require("path");
const fs = require("fs");

const NAVY = "173342", INK = "122C3A", TEAL = "007E83", ORANGE = "C55B32", MUTED = "536B76",
  TINT = "E6F0F1", WHITE = "FFFFFF", LINE = "C9D6DA", MINT = "B8E5E2";
const LOGO = path.join(__dirname, "gtu_logo.png");
const FONT = "Calibri";
const EXT = process.argv.includes("--extended");

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625
pres.theme = { headFontFace: FONT, bodyFontFace: FONT };
pres.title = "Team 21 Final: Can an AI model rate trials like the experts?";
pres.author = "Team 21 (Physios)";

pres.defineSlideMaster({
  title: "CONTENT", background: { color: WHITE },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.45, y: 0.25, w: 9.1, h: 0.65,
    fontFace: FONT, fontSize: 28, bold: true, color: INK, valign: "middle", align: "left", margin: 0 }, text: "" } }],
  slideNumber: { x: 9.2, y: 5.25, w: 0.5, h: 0.25, fontFace: FONT, fontSize: 9, color: MUTED, align: "right" },
});
pres.defineSlideMaster({
  title: "APPENDIX", background: { color: WHITE },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.45, y: 0.2, w: 9.1, h: 0.45,
    fontFace: FONT, fontSize: 18, bold: true, color: INK, valign: "middle", align: "left", margin: 0 }, text: "" } }],
  slideNumber: { x: 9.2, y: 5.3, w: 0.5, h: 0.22, fontFace: FONT, fontSize: 8, color: MUTED, align: "right" },
});
pres.defineSlideMaster({
  title: "DARK", background: { color: NAVY },
  objects: [{ rect: { x: 8.35, y: 0.15, w: 1.3, h: 0.85, fill: { color: WHITE } } }, { image: { path: LOGO, x: 8.43, y: 0.22, w: 1.15, h: 0.72 } },
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.6, w: 7.6, h: 1.0, fontFace: FONT, fontSize: 30, bold: true, color: WHITE, valign: "middle", align: "left", margin: 0 }, text: "" } }],
});

const T = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, fontFace: FONT, color: INK, margin: 0, valign: "top" }, o));
const card = (s, x, y, w, h, fill) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill || TINT }, line: { color: fill || TINT } });
const H = (t, c) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: c || NAVY } } });
const TB = { fontFace: FONT, color: INK, border: { type: "solid", pt: 0.5, color: LINE }, valign: "middle", margin: [0, 0.08, 0, 0.08] };
const bullets = (s, items, o) => T(s, items.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < items.length - 1 } })), Object.assign({ fontSize: 11.5, paraSpaceAfter: 5 }, o));
const arrow = (s, x1, y1, x2, y2) => s.addShape(pres.shapes.LINE, { x: x1, y: Math.min(y1, y2), w: x2 - x1, h: Math.abs(y2 - y1), flipV: y2 < y1, line: { color: MUTED, width: 1.5, endArrowType: "triangle" } });


// ---------- numbers: read from results/run2/*.csv, never typed by hand ----------
function table(name) {
  const lines = fs.readFileSync(path.join(__dirname, "../results/run2", name + ".csv"), "utf8").trim().split(/\r?\n/);
  const cells = (l) => [...l.matchAll(/("(?:[^"]|"")*"|[^,]*)(?:,|$)/g)].map((m) => m[1].replace(/^"|"$/g, "").replace(/""/g, '"'));
  const head = cells(lines[0]);
  return lines.slice(1).map((l) => { const c = cells(l); return Object.fromEntries(head.map((k, i) => [k, c[i]])); });
}
const pick = (rows, want) => { const r = rows.find((x) => Object.entries(want).every(([k, v]) => x[k].startsWith(v))); if (!r) throw new Error("no row " + JSON.stringify(want)); return r; };
const d1 = (v) => (Math.sign(v) * Math.round(Math.abs(v) * 10 + 1e-6) / 10).toFixed(1), d2 = (v) => (Math.sign(v) * Math.round(Math.abs(v) * 100 + 1e-6) / 100).toFixed(2), pc = (v) => Math.round(+v + 1e-6) + "%";
const ci = (r, k) => `${d2(r[k])} [${d2(r[k + "_CI_low"])}, ${d2(r[k + "_CI_high"])}]`;
const FL = "gemini-3.8-flash", CA = "gemini-4-carbon";
const O = table("PEDro_overall"), F = table("PEDro_fulltext_40"), I = table("PEDro_per_item"), P = table("TIDieR_pairwise"), C = table("TIDieR_common_view"),
  MP = table("Models_PEDro"), MT = table("Models_TIDieR"), BASE = table("pedro_summary"), PAIRED = table("pedro_paired");
const all = pick(O, { Set: "All 259" }), test = pick(O, { Set: "Test" }), fAbs = pick(F, { Set: "Full-text", Input: "title" }), fFull = pick(F, { Set: "Full-text", Input: "full" });
const LT = pick(P, { Pair: "LLM - Tansu" }), LG = pick(P, { Pair: "LLM - Guzin" }), TG = pick(P, { Pair: "Tansu - Guzin" });
const total = (w) => pick(C, { Comparison: w, Metric: "mean total" }).Value, same = pick(C, { Comparison: "LLM vs shared", Metric: "exact" });
const mf = (m) => pick(MP, { Set: "Full-text", Model: m }), ma = (m) => pick(MP, { Set: "All 259", Model: m }), mc = (m) => pick(MP, { Set: "Trials rated by both", Model: m }), mt = (m) => pick(MT, { Comparison: m });
const base = (set, system) => BASE.find((r) => r.set === set && r.system === system);
const AX = () => ({ catAxisLabelFontSize: 14, catAxisLabelColor: INK, catAxisLabelFontFace: "+mn-lt", dataLabelFontSize: 14, dataLabelColor: INK, dataLabelFontFace: "+mn-lt", showValue: true,
  dataLabelPosition: "outEnd", valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showTitle: true, titleFontSize: 13, titleColor: MUTED, titleFontFace: "+mn-lt" });

// ---------- 1. Title and answer ----------
{
  const s = pres.addSlide({ masterName: "DARK" });
  T(s, "TEAM 21 · PHYSIOS   |   CSE 484/654 NLP   |   DEC 2026", { x: 0.5, y: 0.28, w: 7.5, h: 0.3, fontSize: 11, color: MINT, bold: true });
  s.addText("Can AI rate trials like the experts?", { placeholder: "title" });
  T(s, "Tansu Birinci Olgun (research lead) · Güzin Kaya Aytutuldu · Derya Uysal", { x: 0.5, y: 1.62, w: 8.5, h: 0.3, fontSize: 14, color: "C9D9DE" });
  [["From the abstract: no", d1(all.MAE), "F2B591"], ["From the full paper: close", d1(fFull.MAE), MINT]].forEach(([h, n, c], i) => {
    const x = 0.5 + i * 4.6;
    card(s, x, 2.25, 4.4, 2.6, "1F4253");
    T(s, h, { x: x + 0.25, y: 2.4, w: 3.9, h: 0.4, fontSize: 18, bold: true, color: WHITE });
    T(s, n, { x: x + 0.25, y: 2.85, w: 3.9, h: 1.15, fontSize: 66, bold: true, color: c, valign: "middle" });
    T(s, "points off the PEDro score (0–10), on average", { x: x + 0.25, y: 4.15, w: 3.9, h: 0.5, fontSize: 14, color: "C9D9DE" });
  });
  s.addNotes(`We asked whether an AI model can rate physiotherapy trials like experts do. From the abstract it cannot: it is ${d1(all.MAE)} points off on ${all.N} trials. With the full paper it comes close: ${d1(fFull.MAE)} points off on ${fFull.N} trials.`);
}

// ---------- 2. Why and what ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Rating trials by hand is slow. Can AI help?", { placeholder: "title" });
  T(s, "Experts read every physiotherapy trial and rate it. We tested an AI model on two of these ratings.", { x: 0.45, y: 1.05, w: 9.1, h: 0.7, fontSize: 16, color: MUTED });
  [["PEDro", "How trustworthy is the trial?", "11 yes/no items, score 0–10", "Compared with the official PEDro score"],
   ["TIDieR", "How clearly is the treatment described?", "12 items, score 0–24", "Compared with our two physiotherapists"]].forEach(([h, q, a, b], i) => {
    const x = 0.45 + i * 4.7;
    card(s, x, 1.95, 4.4, 2.95);
    T(s, h, { x: x + 0.25, y: 2.1, w: 3.9, h: 0.5, fontSize: 26, bold: true, color: TEAL });
    T(s, q, { x: x + 0.25, y: 2.7, w: 3.9, h: 0.7, fontSize: 18, bold: true });
    T(s, a, { x: x + 0.25, y: 3.55, w: 3.9, h: 0.35, fontSize: 14, color: MUTED });
    T(s, b, { x: x + 0.25, y: 4.0, w: 3.9, h: 0.6, fontSize: 14, color: MUTED });
  });
  s.addNotes("Closest work: Huang 2025, Lai 2024 and Vidor 2026 use AI models for risk-of-bias tools. New here: PEDro and TIDieR, and telerehabilitation trials.");
}

// ---------- 3. Data and method ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("The same questions, with a short or a full text", { placeholder: "title" });
  [[all.N, "trials: title + abstract", "PEDro", 1.2], [fFull.N, "trials: full paper (PDF)", "PEDro and TIDieR", 2.85]].forEach(([n, l, t, y]) => {
    card(s, 0.45, y, 3.3, 1.4);
    T(s, String(n), { x: 0.65, y: y + 0.1, w: 1.1, h: 1.2, fontSize: 36, bold: true, color: TEAL, valign: "middle" });
    T(s, [{ text: l, options: { bold: true, breakLine: true } }, { text: t, options: { color: MUTED } }], { x: 1.75, y: y + 0.1, w: 1.9, h: 1.2, fontSize: 14, valign: "middle" });
  });
  arrow(s, 3.85, 1.9, 4.35, 2.4); arrow(s, 3.85, 3.55, 4.35, 3.05);
  card(s, 4.45, 1.95, 2.15, 1.55, "FBE7DE");
  T(s, [{ text: "AI model", options: { bold: true, color: ORANGE, fontSize: 18, breakLine: true } }, { text: "answers each item with a quote" }], { x: 4.6, y: 2.0, w: 1.85, h: 1.45, fontSize: 14, valign: "middle" });
  arrow(s, 6.7, 2.72, 7.2, 2.72);
  card(s, 7.3, 1.95, 2.25, 1.55);
  T(s, [{ text: "Compare", options: { bold: true, color: TEAL, fontSize: 18, breakLine: true } }, { text: "with the experts' ratings" }], { x: 7.45, y: 2.0, w: 1.95, h: 1.45, fontSize: 14, valign: "middle" });
  T(s, "The AI never saw the PEDro scores, and we did not train it. Main model: Gemini 3.8 Flash.", { x: 0.45, y: 4.55, w: 9.1, h: 0.45, fontSize: 14, color: MUTED });
  s.addNotes(`All ${all.N} trials have a confirmed PEDro score: 20 pilot, 30 development, ${test.N} test. An abstract was available for ${pick(O, { Set: "Abstract available" }).N} of them; for the others the AI saw only the title. The ${fFull.N} full papers are the ones our two physiotherapists rated.`);
}

// ---------- Extended deck: evaluation method ----------
if (EXT) {
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("How we measure", { placeholder: "title" });
  [["Main metric", "PEDro: average error in points (MAE). Lower is better."],
   ["Baselines", "Guess “6” (the median score) for every trial, and simple keyword rules."],
   ["95% range", "We redraw the trials at random 5,000 times (bootstrap) and keep the middle 95% of the results."],
   ["Real difference", "At least 0.5 points, and the whole 95% range is on one side of zero."],
   ["TIDieR", "Same label (%), weighted kappa for items, ICC for total scores."]].forEach(([h, b], i) => {
    const y = 1.08 + i * 0.8;
    card(s, 0.45, y, 2.3, 0.66);
    T(s, h, { x: 0.65, y, w: 2.0, h: 0.66, fontSize: 16, bold: true, color: TEAL, valign: "middle" });
    T(s, b, { x: 3.0, y, w: 6.55, h: 0.66, fontSize: 16, valign: "middle" });
  });
  s.addNotes("The metric, the baseline and the 0.5-point threshold for PEDro were fixed before we saw any AI result. Bootstrap: whole trials are drawn with replacement, 5,000 times, seed 2026; the 2.5th and 97.5th percentiles are the limits. When two systems are compared, we resample the difference on the same trials (paired). Temperature is 0 and there is one run per trial, so the range shows uncertainty from the choice of trials, not from repeated AI runs.");
}

// ---------- Extended deck: main results table ----------
if (EXT) {
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Main result: the AI needs the full paper", { placeholder: "title" });
  const FT = "full-text 40", w1 = (set, sys) => pc(100 * base(set, sys).within1), m = (set, sys) => { const r = base(set, sys); return `${d2(r.MAE)} [${d2(r.MAE_lo)}, ${d2(r.MAE_hi)}]`; };
  const c = (t, o) => ({ text: t, options: Object.assign({ align: "center" }, o) }), HC = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: NAVY }, align: "center" } });
  const best = { bold: true, color: TEAL, fill: { color: TINT } };
  s.addTable([[H("PEDro error [95% range]"), HC(`Test set, ${test.N} trials`), HC(`Full-paper set, ${fFull.N} trials`), HC("Within 1 point*")],
    ["Baseline: guess “6”", c(m("test", "guess 6")), c(m(FT, "guess 6")), c(w1(FT, "guess 6"))],
    ["Baseline: keyword rules", c(m("test", "keyword")), c(m(FT, "keyword")), c(w1(FT, "keyword"))],
    ["AI, title + abstract", c(m("test", "LLM abstract")), c(m(FT, "LLM abstract")), c(w1(FT, "LLM abstract"))],
    [{ text: "AI, full paper", options: best }, c("not run", { color: MUTED, fill: { color: TINT } }), c(m(FT, "LLM full text"), best), c(w1(FT, "LLM full text"), best)]],
    Object.assign({}, TB, { x: 0.45, y: 1.05, w: 9.1, colW: [2.95, 2.25, 2.35, 1.55], fontSize: 14, rowH: 0.42 }));
  const pr = (B) => { const r = PAIRED.find((x) => x.set === FT && x.A === "LLM full text" && x.B === B); return [d2(r.MAE_A_minus_B), `[${d2(r.MAE_A_minus_B_lo)}, ${d2(r.MAE_A_minus_B_hi)}]`]; };
  [["vs AI with abstract", pr("LLM abstract"), "real difference", TEAL], ["vs keyword rules", pr("keyword"), "real difference", TEAL], ["vs guess “6”", pr("guess 6"), "not proven", ORANGE]].forEach(([h, [v, r], t, col], i) => {
    const x = 0.45 + i * 3.1;
    card(s, x, 3.4, 2.9, 1.5);
    T(s, h, { x: x + 0.15, y: 3.48, w: 2.6, h: 0.3, fontSize: 14, color: MUTED });
    T(s, [{ text: v, options: { fontSize: 28, bold: true, color: col } }, { text: "  " + r, options: { fontSize: 14 } }], { x: x + 0.15, y: 3.8, w: 2.65, h: 0.55, valign: "middle" });
    T(s, t, { x: x + 0.15, y: 4.42, w: 2.6, h: 0.35, fontSize: 16, bold: true, color: col });
  });
  T(s, `Cards: error of the AI with the full paper minus the other system, same ${fFull.N} trials.   * Full-paper set.`, { x: 0.45, y: 5.0, w: 8.6, h: 0.25, fontSize: 11, color: MUTED });
  s.addNotes(`Read the last row first. With the full paper the error is ${d2(fFull.MAE)} points. Guessing 6 gives ${d2(base(FT, "guess 6").MAE)} on the same trials, because most trials score close to 6. The AI is ${d2(-pr("guess 6")[0])} better, but the range includes zero and the gain is below 0.5, so we do not claim that it beats the guess. A guess also gives no item answers; the AI agrees with PEDro on ${pc(fFull.Item_agreement_pct)} of the scored items. The full-paper trials are pilot and development trials. The full papers of the test set were not run.`);
}

// ---------- 4. Result 1 ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("PEDro: the full paper makes the difference", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [{ name: "Average error", labels: ["Title + abstract", "Full paper"], values: [+fAbs.MAE, +fFull.MAE] }],
    { x: 0.35, y: 1.05, w: 5.3, h: 3.95, barDir: "col", barGapWidthPct: 70, chartColors: [MUTED, TEAL], dataLabelFormatCode: "0.0", valAxisMinVal: 0, valAxisMaxVal: 5.5, showLegend: false, ...AX(),
      dataLabelFontSize: 20, title: `Average error in points, same ${fFull.N} trials (lower is better)`, altText: "Bar chart of the average PEDro error with abstract and with full paper" });
  card(s, 5.95, 1.15, 3.6, 1.75);
  T(s, pc(fFull.Within1_pct), { x: 6.15, y: 1.25, w: 3.2, h: 0.85, fontSize: 48, bold: true, color: TEAL, valign: "middle" });
  T(s, "of full-paper scores are within 1 point of PEDro", { x: 6.15, y: 2.15, w: 3.2, h: 0.6, fontSize: 14 });
  card(s, 5.95, 3.15, 3.6, 1.75);
  T(s, d1(all.MAE), { x: 6.15, y: 3.25, w: 3.2, h: 0.85, fontSize: 48, bold: true, color: ORANGE, valign: "middle" });
  T(s, `points off when all ${all.N} trials are rated from the abstract`, { x: 6.15, y: 4.15, w: 3.2, h: 0.6, fontSize: 14 });
  s.addNotes(`Abstract: ${ci(fAbs, "MAE")}. Full paper: ${ci(fFull, "MAE")}. If asked about simple baselines: guessing 6 for every trial gives ${d2(base("full-text 40", "guess 6").MAE)} on the same ${fFull.N} trials. The full-paper result is better, but that difference is not proven. See appendix A2.`);
}

// ---------- 5. Why ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Why? The evidence is not in the abstract", { placeholder: "title" });
  const show = [["4", "Similar groups at start"], ["3", "Hidden allocation"], ["7", "Blinded assessors"], ["8", "Follow-up over 85%"], ["9", "Intention to treat"]];
  const val = (set) => show.map(([k]) => +I.find((r) => r.Set.startsWith(set) && r.Item_no === k).Agreement_pct);
  s.addChart(pres.charts.BAR, [{ name: "Title + abstract", labels: show.map((x) => x[1]), values: val("Abstract, same") }, { name: "Full paper", labels: show.map((x) => x[1]), values: val("Full text") }],
    { x: 0.35, y: 1.0, w: 6.0, h: 4.15, barDir: "bar", barGapWidthPct: 45, chartColors: [MUTED, TEAL], dataLabelFormatCode: '0"%"', catAxisOrientation: "maxMin", valAxisMinVal: 0, valAxisMaxVal: 110,
      showLegend: true, legendPos: "b", legendFontSize: 14, legendColor: INK, legendFontFace: "+mn-lt", ...AX(), title: "Same answer as PEDro, 5 of the 11 items", altText: "Bar chart of agreement with PEDro for five items" });
  card(s, 6.65, 1.15, 2.9, 1.95);
  T(s, `${pc(fAbs.Item_agreement_pct)} → ${pc(fFull.Item_agreement_pct)}`, { x: 6.8, y: 1.25, w: 2.65, h: 0.8, fontSize: 28, bold: true, color: TEAL, valign: "middle" });
  T(s, "same answer as PEDro, all scored items", { x: 6.8, y: 2.1, w: 2.6, h: 0.8, fontSize: 14 });
  T(s, [{ text: "Still weak: ", options: { bold: true, color: ORANGE } }, { text: "intention to treat, even with the full paper." }], { x: 6.8, y: 3.4, w: 2.7, h: 1.2, fontSize: 16 });
  s.addNotes("An abstract often says that patients were randomized, but not that the allocation was hidden. Experts find this in the full paper, and so does the AI.");
}

// ---------- Extended deck: error analysis ----------
const ERR = EXT ? table("error_analysis_pedro_fulltext") : [];
if (EXT) {
  const s = pres.addSlide({ masterName: "CONTENT" });
  const n = (k) => ERR.filter((r) => r.code === k).length, fp = ERR.filter((r) => r.type === "FP").length, answers = 11 * fFull.N;
  s.addText(`Error analysis: all ${ERR.length} errors with the full paper`, { placeholder: "title" });
  T(s, [{ text: `${ERR.length} of ${answers} answers differ from PEDro. `, options: { bold: true } }, { text: `In ${fp} the AI said Yes and PEDro No; in ${ERR.length - fp} the reverse.` }], { x: 0.45, y: 0.95, w: 9.1, h: 0.35, fontSize: 15, valign: "middle" });
  const row = (h, k, ex, col) => [{ text: h, options: { bold: true } }, { text: String(n(k)), options: { bold: true, fontSize: 20, color: col || TEAL, align: "center" } }, { text: ex }];
  s.addTable([[H("Type of error"), { text: "Errors", options: { bold: true, color: WHITE, fill: { color: NAVY }, align: "center" } }, H("Example")],
    row("AI says Yes without a clear statement", "A", "T214: 21 of 152 patients left out of the analysis. The AI still accepted “intention to treat”.", ORANGE),
    row("Paper unclear, or it supports the AI", "D", "T114: the paper says “assessor-blinded”, but PEDro says No."),
    row("AI misses evidence in the paper", "B", "T168: sealed envelopes are described. The AI said allocation was not hidden."),
    row("Eligibility criteria (not in the score)", "E", "T178: criteria are listed, but PEDro says No. PEDro also asks where patients came from."),
    row("Limit or time point judged differently", "C", "T073: 95% stayed until the end of treatment, 79% until week 8.")],
    Object.assign({}, TB, { x: 0.45, y: 1.4, w: 9.1, colW: [3.1, 0.8, 5.2], fontSize: 14, rowH: [0.34, 0.58, 0.58, 0.58, 0.58, 0.58] }));
  T(s, "Categories: first reading with AI support (Claude); our physiotherapists still have to confirm them.", { x: 0.45, y: 4.95, w: 8.6, h: 0.25, fontSize: 11, color: MUTED });
  s.addNotes(`The final system is Gemini 3.8 Flash with the full paper: ${fFull.N} trials, 11 items, ${answers} answers. The largest group is over-generous answers, mostly item 9, intention to treat (${ERR.filter((r) => r.item === "9").length} errors in total). In ${n("D")} cases the paper is unclear or supports the AI, so the PEDro label should be checked again; we still count them as errors. Gemini 4 Carbon makes ${ERR.filter((r) => r.second_model_same_error === "1").length} of the same ${ERR.length} errors, so a larger model does not solve this. Next step for the prompt: add PEDro's own rules for items 1, 3 and 9. Full list: results/run2/error_analysis_pedro_fulltext.csv.`);
}

// ---------- 6. Result 2 ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("TIDieR: the AI agrees like a third rater", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [{ name: "Same label", labels: ["AI – Tansu", "AI – Güzin", "Tansu – Güzin"], values: [LT, LG, TG].map((r) => +r.Exact_agreement_pct) }],
    { x: 0.35, y: 1.05, w: 5.3, h: 3.95, barDir: "col", barGapWidthPct: 60, chartColors: [TEAL, TEAL, MUTED], dataLabelFormatCode: '0"%"', valAxisMinVal: 0, valAxisMaxVal: 100, showLegend: false, ...AX(),
      dataLabelFontSize: 20, title: `Items with the same label, ${LT.N_trials} trials, full paper`, altText: "Bar chart of agreement between the AI and the two raters" });
  card(s, 5.95, 1.15, 3.6, 2.2);
  T(s, "But the AI is more generous", { x: 6.15, y: 1.27, w: 3.2, h: 0.35, fontSize: 16, bold: true, color: ORANGE });
  s.addTable([["AI", "LLM"], ["Tansu", "Tansu"], ["Güzin", "Guzin"]].map(([n, k]) => [{ text: n }, { text: `${d1(total(k))} / 24`, options: { bold: true, align: "right" } }]),
    { x: 6.15, y: 1.75, w: 3.2, colW: [1.6, 1.6], rowH: 0.45, fontSize: 18, fontFace: FONT, color: INK, border: { type: "none" }, margin: 0, valign: "middle" });
  card(s, 5.95, 3.6, 3.6, 1.3);
  T(s, [{ text: pc(same.Value) + " ", options: { bold: true, color: TEAL, fontSize: 28 } }, { text: "match where both physiotherapists gave the same label" }], { x: 6.15, y: 3.65, w: 3.2, h: 1.2, fontSize: 14, valign: "middle" });
  s.addNotes(`Weighted kappa: AI–Tansu ${d2(LT.Weighted_kappa)}, AI–Güzin ${d2(LG.Weighted_kappa)}, Tansu–Güzin ${d2(TG.Weighted_kappa)}. On total scores the two physiotherapists agree better with each other (ICC ${d2(TG.Total_ICC)}) than with the AI (${d2(LT.Total_ICC)} and ${d2(LG.Total_ICC)}). The AI gives higher scores most of all for when and how much, and for tailoring.`);
}

// ---------- 7. Models ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("A larger model is not clearly better", { placeholder: "title" });
  const L = (t) => ({ text: t, options: { bold: true } }), V = (t) => ({ text: t, options: { align: "center" } }), HC = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: NAVY }, align: "center" } });
  s.addTable([[H(""), HC("Gemini 3.8 Flash"), HC("Gemini 4 Carbon")],
    [L(`PEDro error, abstract (${all.N} trials)`), V(d2(ma(FL).MAE)), V(d2(ma(CA).MAE) + "*")],
    [L(`PEDro error, full paper (${fFull.N} trials)`), V(d2(mf(FL).MAE)), V(d2(mf(CA).MAE))],
    [L("TIDieR, same label as Tansu"), V(pc(mt(FL).Tansu_agreement_pct)), V(pc(mt(CA).Tansu_agreement_pct))],
    [L("TIDieR, same label as Güzin"), V(pc(mt(FL).Guzin_agreement_pct)), V(pc(mt(CA).Guzin_agreement_pct))]],
    Object.assign({}, TB, { x: 0.45, y: 1.1, w: 9.1, colW: [4.3, 2.4, 2.4], fontSize: 16, rowH: 0.52 }));
  card(s, 0.45, 3.95, 9.1, 0.8);
  T(s, [{ text: "Reading the full paper matters far more than using a larger model.", options: { bold: true, color: TEAL } }], { x: 0.65, y: 3.95, w: 8.7, h: 0.8, fontSize: 18, valign: "middle" });
  T(s, `* ${mc(CA).N} trials rated, ${all.N - mc(CA).N} projected`, { x: 0.45, y: 4.95, w: 6, h: 0.25, fontSize: 11, color: MUTED });
  s.addNotes(`Full paper: Carbon minus Flash ${ci(mf(CA), "MAE_minus_reference")} points, so no proven difference. The star: Carbon rated ${mc(CA).N} of the ${all.N} abstracts; the other ${all.N - mc(CA).N} are projected from Flash's result on all trials plus the difference between the two models.`);
}

// ---------- 8. Conclusion ----------
{
  const s = pres.addSlide({ masterName: "DARK" });
  s.addText("AI can help, if it reads the full paper", { placeholder: "title" });
  [["What we found", ["Abstract alone: not usable", "Full paper: close to the experts", "Larger model: no clear gain"]],
   ["Limits", [`Only ${fFull.N} full papers`, "None from the locked test set", "52 AI quotes still to check"]],
   ["Next", ["Full papers from the test set", "Settle the raters' 139 differences", "Experts check, AI drafts"]]].forEach(([h, it], i) => {
    const x = 0.5 + i * 3.05;
    card(s, x, 1.85, 2.85, 2.45, "1F4253");
    T(s, h, { x: x + 0.2, y: 2.0, w: 2.5, h: 0.4, fontSize: 18, bold: true, color: MINT });
    T(s, it.map((t, k) => ({ text: t, options: { breakLine: k < it.length - 1 } })), { x: x + 0.2, y: 2.5, w: 2.5, h: 1.7, fontSize: 15, color: WHITE, paraSpaceAfter: 6 });
  });
  T(s, "Thank you. Questions?", { x: 0.5, y: 4.65, w: 6, h: 0.45, fontSize: 20, bold: true, color: WHITE });
  s.addNotes("One sentence to remember: give the AI the full paper, and let experts check its answers.");
}

// ---------- Appendix ----------
function appSlide(title, fields) {
  const s = pres.addSlide({ masterName: "APPENDIX" });
  s.addText(title, { placeholder: "title" });
  let y = 0.75;
  fields.forEach(([h, body, hgt, fs]) => {
    if (h) { T(s, h, { x: 0.45, y, w: 9.1, h: 0.24, fontSize: 11, bold: true, color: TEAL }); y += 0.25; }
    if (body) T(s, body, { x: 0.45, y, w: 9.1, h: hgt, fontSize: fs || 9.5 });
    y += hgt + 0.1;
  });
  return s;
}

const g6 = base("full-text 40", "guess 6"), g6p = PAIRED.find((r) => r.set === "full-text 40" && r.A === "LLM full text" && r.B === "guess 6");
const ABSTRACT = `Rating trials with the PEDro and TIDieR scales takes expert time. We tested whether a zero-shot large language model (Gemini 3.8 Flash) can reproduce expert ratings of telerehabilitation trials. From titles and abstracts of ${all.N} trials with confirmed PEDro scores, the mean absolute error (MAE) was ${d2(all.MAE)} points (95% CI ${d2(all.MAE_CI_low)}–${d2(all.MAE_CI_high)}). With the full text of ${fFull.N} trials it was ${d2(fFull.MAE)} (${d2(fFull.MAE_CI_low)}–${d2(fFull.MAE_CI_high)}), against ${d2(fAbs.MAE)} from the abstracts of the same trials; item agreement rose from κ = ${d2(fAbs.Item_kappa)} to ${d2(fFull.Item_kappa)}. Guessing 6 for every trial gave ${d2(g6.MAE)}, and the advantage of the full-text model over this guess was not proven. On TIDieR, the model agreed with two physiotherapists on ${pc(LT.Exact_agreement_pct)} and ${pc(LG.Exact_agreement_pct)} of items; they agreed with each other on ${pc(TG.Exact_agreement_pct)}. The model gave higher total scores. A larger model (Gemini 4 Carbon) was not clearly better. The full-text trials were not from the locked test set.`;
appSlide("Appendix A1 · Abstract", [["Can an AI model rate telerehabilitation trials like the experts?", ABSTRACT, 3.6, 14]]);

{
  const s = appSlide("Appendix A2 · Full results: PEDro", []);
  const row = (n, k, r) => [n, k, ci(r, "MAE"), d2(r.Bias), pc(r.Exact_pct), pc(r.Within1_pct), r.Item_kappa ? d2(r.Item_kappa) : "–", r.Total_ICC ? d2(r.Total_ICC) : "–"];
  const b = (n, set, sys) => { const r = base(set, sys); const c = (k) => `${d2(r[k])} [${d2(r[k + "_lo"])}, ${d2(r[k + "_hi"])}]`; return [n, r.n, c("MAE"), d2(r.bias), pc(100 * r.exact), pc(100 * r.within1), "–", "–"]; };
  s.addTable([["PEDro: system and input", "n", "MAE [95% CI]", "Bias", "Exact", "±1", "Item κ", "ICC"].map((t) => H(t)),
    row("Flash, abstract, all trials", all.N, all), row("Flash, abstract, test set", test.N, test), b("Guess 6, test set", "test", "guess 6"), b("Keyword rules, test set", "test", "keyword"),
    row("Flash, abstract, trials rated by both models", mc(FL).N, mc(FL)), row("Carbon, abstract, trials rated by both models", mc(CA).N, mc(CA)),
    row("Flash, abstract, full-text trials", fAbs.N, fAbs), row("Flash, full text", fFull.N, fFull), row("Carbon, full text", mf(CA).N, mf(CA)), b("Guess 6, full-text trials", "full-text 40", "guess 6")],
    Object.assign({}, TB, { x: 0.45, y: 0.72, w: 9.1, colW: [3.35, 0.5, 1.75, 0.7, 0.7, 0.7, 0.7, 0.7], fontSize: 11, rowH: 0.36 }));
}
{
  const s = appSlide("Appendix A2 · Full results: TIDieR and settings", []);
  const tr = (n, r, w) => [n, `${d1(r[w + "_agreement_pct"])}%`, d2(r[w + "_weighted_kappa"]), d2(r[w + "_total_ICC"])];
  s.addTable([["TIDieR, 40 trials, full text", "Same label", "Weighted κ", "Total ICC"].map((t) => H(t)),
    tr("Flash – Tansu", mt(FL), "Tansu"), tr("Flash – Güzin", mt(FL), "Guzin"), tr("Carbon – Tansu", mt(CA), "Tansu"), tr("Carbon – Güzin", mt(CA), "Guzin"),
    ["Tansu – Güzin", `${d1(TG.Exact_agreement_pct)}%`, d2(TG.Weighted_kappa), d2(TG.Total_ICC)]],
    Object.assign({}, TB, { x: 0.45, y: 0.8, w: 9.1, colW: [4.0, 1.7, 1.7, 1.7], fontSize: 14, rowH: 0.4 }));
  T(s, `PEDro error, Flash full text minus guess 6: ${d2(g6p.MAE_A_minus_B)} [${d2(g6p.MAE_A_minus_B_lo)}, ${d2(g6p.MAE_A_minus_B_hi)}], not proven.\n\nZero-shot, one call per trial, temperature 0, JSON with a quote per item. 95% CI: 5,000 bootstrap resamples over trials, seed 2026. “Unclear” counts as “Partial”.`,
    { x: 0.45, y: 3.5, w: 9.1, h: 1.6, fontSize: 14, color: MUTED });
}

if (EXT) {
  const s = appSlide(`Appendix A2 · Error analysis: the ${ERR.length} errors by PEDro item`, []);
  const items = [["1", "Eligibility criteria (not scored)"], ["2", "Random allocation"], ["3", "Hidden allocation"], ["4", "Similar groups at start"], ["7", "Blinded assessors"], ["8", "Follow-up over 85%"], ["9", "Intention to treat"], ["11", "Point and spread values"]];
  const codes = ["A", "D", "B", "E", "C"], cnt = (f) => { const k = ERR.filter(f).length; return { text: k ? String(k) : "–", options: { align: "center" } }; };
  const hc = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: NAVY }, align: "center" } }), bold = (c) => { c.options.bold = true; return c; };
  s.addTable([[H("Item"), ...["Yes, not stated", "Paper unclear / supports AI", "Missed in paper", "Criteria listed", "Limit / time point", "Total", "AI Yes, PEDro No", "AI No, PEDro Yes"].map(hc)],
    ...items.map(([k, t]) => [`${k}  ${t}`, ...codes.map((c) => cnt((r) => r.item === k && r.code === c)), bold(cnt((r) => r.item === k)), cnt((r) => r.item === k && r.type === "FP"), cnt((r) => r.item === k && r.type === "FN")]),
    [{ text: "Total", options: { bold: true } }, ...codes.map((c) => bold(cnt((r) => r.code === c))), bold(cnt(() => true)), bold(cnt((r) => r.type === "FP")), bold(cnt((r) => r.type === "FN"))]],
    Object.assign({}, TB, { x: 0.45, y: 0.8, w: 9.1, colW: [2.3, 0.85, 0.85, 0.85, 0.85, 0.85, 0.85, 0.85, 0.85], fontSize: 11, rowH: 0.35 }));
  T(s, "Items 5, 6 and 10 have no errors. Every error with its reason: results/run2/error_analysis_pedro_fulltext.csv", { x: 0.45, y: 4.85, w: 8.6, h: 0.3, fontSize: 11, color: MUTED });
}

appSlide("Appendix A3 · Changes since the mid-project", [
  ["Question", "Extended. The first question was whether the AI beats a constant guess of 6 by at least 0.5 points from the abstract: it does not. We added full texts and TIDieR.", 0.55, 12],
  ["Data", `Same frozen split. The AI has now rated all ${all.N} trials from the abstract and ${fFull.N} from the full text (27 development, 13 pilot). One PEDro record (T060) carries the abstract of another trial; it was kept.`, 0.55, 12],
  ["Method", "Model fixed to Gemini 3.8 Flash (Gemini 2.5 Flash is no longer available to new users); Gemini 4 Carbon added as a second model. The two-step “quote, then decide” method was not tried.", 0.55, 12],
  ["TIDieR", "40 trials rated by both physiotherapists. Rater 2's first attempt at the new trials was in a file that also showed rater 1's labels, so it was repeated blind; only the blind ratings are reported. 139 disagreements go to consensus.", 0.75, 12],
]);

appSlide("Appendix A4 · References", [[null,
  "[1] Huang J, et al. LLM-assisted risk-of-bias assessment in randomized controlled trials using RoB 2. J Med Internet Res. 2025;27:e70450. doi:10.2196/70450\n\n" +
  "[2] Lai H, Ge L, Sun M, et al. Assessing the risk of bias in randomized clinical trials with large language models. JAMA Netw Open. 2024;7(5):e2412687. doi:10.1001/jamanetworkopen.2024.12687\n\n" +
  "[3] Vidor et al. Assessing the risk of bias of clinical trials with LLMs and ROBUST-RCT. Sci Rep. 2026;16:13723. doi:10.1038/s41598-026-44303-z\n\n" +
  "[4] Maher CG, Sherrington C, Herbert RD, Moseley AM, Elkins M. Reliability of the PEDro scale for rating quality of randomized controlled trials. Phys Ther. 2003;83(8):713–721. doi:10.1093/ptj/83.8.713\n\n" +
  "[5] de Morton NA. The PEDro scale is a valid measure of the methodological quality of clinical trials: a demographic study. Aust J Physiother. 2009;55(2):129–133.\n\n" +
  "[6] Hoffmann TC, Glasziou PP, Boutron I, et al. Better reporting of interventions: template for intervention description and replication (TIDieR) checklist and guide. BMJ. 2014;348:g1687.\n\n" +
  "[7] Koo TK, Li MY. A guideline of selecting and reporting intraclass correlation coefficients for reliability research. J Chiropr Med. 2016;15(2):155–163.\n\n" +
  "[8] Shi W, Zhang Y, Bian Y, et al. The physical and psychological effects of telerehabilitation-based exercise for patients with nonspecific low back pain: prospective randomized controlled trial. JMIR mHealth uHealth. 2024;12:e56580.\n\n" +
  "Data: Physiotherapy Evidence Database (PEDro), Advanced Search export, 11 Nov 2026, used under PEDro terms of use.", 4.4]]);

appSlide("Appendix A5 · Reproducibility", [
  ["Repository", "https://github.com/deryaauysl/Physios-NLP-Project. The PEDro export, abstracts, papers and raw AI answers are not shared (copyright).", 0.45, 12],
  ["Baselines, one command", "./run_all.sh", 0.25, 12],
  ["AI runs", "python src/run2.py --task pedro_abstract --split all   (also: pedro_fulltext, tidier_fulltext; --model gemini-4-carbon)", 0.25, 12],
  ["Tables, charts, slides", "src/evaluate_run2.py, src/final_tables.py, src/build_charts.py, src/build_reports.py; node slides/build_final.js", 0.25, 12],
  ["Seeds and versions", "Split 2026 · bootstrap 2026 · temperature 0 · Python 3.12 · google-genai ≥ 1.0", 0.25, 12],
]);

appSlide("Appendix A6 · Contributions and AI use", [
  ["Tansu Birinci Olgun (research lead)", "Research question and clinical framing, PEDro/TIDieR criteria, related work, TIDieR rater (40 trials), ablation and published-comparison section.", 0.45, 12],
  ["Güzin Kaya Aytutuldu", "Clinical review, TIDieR rater, full-text retrieval, interpretation of results.", 0.25, 12],
  ["Derya Uysal", "Data pipeline, frozen split, baselines, AI runs, evaluation and bootstrap, error analysis, slides.", 0.25, 12],
  ["AI tools", "Claude (Anthropic): code drafting, analysis scripts, error categorisation support, slides and text editing. ChatGPT/Codex: proposal drafting. Gemini 3.8 Flash and Gemini 4 Carbon: the systems under test.", 0.65, 12],
]);

const out = process.argv.slice(2).find((a) => !a.startsWith("--")) || path.join(__dirname, EXT ? "Team21_Final_extended.pptx" : "Team21_Final.pptx");
pres.writeFile({ fileName: out }).then(() => console.log("wrote", out));
