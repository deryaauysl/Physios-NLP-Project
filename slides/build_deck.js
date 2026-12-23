// Team 21 mid-project deck. node slides/build_deck.js  -> slides/Team21_MidProject.pptx
const pptxgen = require("pptxgenjs");
const path = require("path");
const fs = require("fs");

const NAVY = "173342", INK = "122C3A", TEAL = "007E83", ORANGE = "C55B32", MUTED = "536B76",
  TINT = "E6F0F1", WHITE = "FFFFFF", LINE = "C9D6DA", MINT = "B8E5E2";
const LOGO = path.join(__dirname, "gtu_logo.png");
const FONT = "Calibri";

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625
pres.theme = { headFontFace: FONT, bodyFontFace: FONT };
pres.title = "Team 21 Mid-Project: LLM reproduction of PEDro scores";
pres.author = "Team 21 (Physios)";

pres.defineSlideMaster({
  title: "CONTENT", background: { color: WHITE },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.45, y: 0.25, w: 9.1, h: 0.6,
    fontFace: FONT, fontSize: 24, bold: true, color: INK, valign: "middle", align: "left", margin: 0 }, text: "" } }],
  slideNumber: { x: 9.2, y: 5.25, w: 0.5, h: 0.25, fontFace: FONT, fontSize: 9, color: MUTED, align: "right" },
});
pres.defineSlideMaster({
  title: "APPENDIX", background: { color: WHITE },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.45, y: 0.2, w: 9.1, h: 0.45,
    fontFace: FONT, fontSize: 18, bold: true, color: INK, valign: "middle", align: "left", margin: 0 }, text: "" } }],
  slideNumber: { x: 9.2, y: 5.3, w: 0.5, h: 0.22, fontFace: FONT, fontSize: 8, color: MUTED, align: "right" },
});
pres.defineSlideMaster({ title: "DARK", background: { color: NAVY } });

const T = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, fontFace: FONT, color: INK, margin: 0, valign: "top" }, o));
const card = (s, x, y, w, h, fill) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill || TINT }, line: { color: fill || TINT } });
const note = (s, text) => T(s, text, { x: 0.45, y: 5.22, w: 8.6, h: 0.3, fontSize: 9, color: MUTED, italic: true });

// ---------- 1. Research question ----------
{
  const s = pres.addSlide({ masterName: "DARK" });
  T(s, "TEAM 21 · PHYSIOS   |   CSE 484/654 NLP · MID-PROJECT · 12 NOV 2026", { x: 0.5, y: 0.35, w: 7, h: 0.3, fontSize: 10, color: MINT, bold: true, charSpacing: 1 });
  s.addImage({ path: LOGO, x: 8.45, y: 0.2, w: 1.15, h: 0.72 });
  T(s, "Can an LLM reproduce confirmed PEDro scores for telerehabilitation trials?", { x: 0.5, y: 0.75, w: 8.2, h: 0.95, fontSize: 26, bold: true, color: WHITE, valign: "middle" });
  card(s, 0.5, 1.85, 5.15, 2.95, "1F4253");
  T(s, "RESEARCH QUESTION (REVISED)", { x: 0.7, y: 2.0, w: 4.8, h: 0.25, fontSize: 10, bold: true, color: MINT });
  T(s, "On a frozen test set of 209 telerehabilitation RCTs with confirmed PEDro ratings, does a zero-shot LLM reproduce the PEDro total score with a mean absolute error (MAE) at least 0.5 points lower than a constant-score baseline (MAE 1.07)?",
    { x: 0.7, y: 2.3, w: 4.8, h: 1.45, fontSize: 13, color: WHITE });
  T(s, [{ text: "Answer is NO if ", options: { bold: true, color: "F2B591" } },
        { text: "the paired bootstrap 95% CI of (LLM MAE − constant MAE) is not wholly below −0.5.", options: { color: WHITE } }],
    { x: 0.7, y: 3.85, w: 4.8, h: 0.8, fontSize: 12 });
  T(s, "CHANGED SINCE THE PROPOSAL, AND WHY", { x: 5.95, y: 1.9, w: 3.6, h: 0.25, fontSize: 10, bold: true, color: MINT });
  const ch = [
    ["Test set 250 → 209", "Only 259 of 308 records have a confirmed PEDro rating."],
    ["Margin: MAE ≤ 1 → beat a constant", "Predicting “6” for every trial already gives MAE 1.07, so ≤ 1 is not informative."],
    ["Mid-project input: title + abstract", "The export has no full texts; full-text retrieval is in progress."],
  ];
  ch.forEach(([h, b], i) => {
    const y = 2.25 + i * 0.85;
    T(s, h, { x: 5.95, y, w: 3.6, h: 0.27, fontSize: 12, bold: true, color: WHITE });
    T(s, b, { x: 5.95, y: y + 0.28, w: 3.6, h: 0.5, fontSize: 11, color: "C9D9DE" });
  });
  T(s, "Model: Gemini 3.8 Flash, zero-shot, temperature 0. Secondary question (TIDieR, 30 dev trials, two physiotherapists): annotation starting.", { x: 0.5, y: 5.0, w: 9, h: 0.3, fontSize: 10, color: "9FB4BC", italic: true });
  s.addNotes("Research question slide.");
}

// ---------- 2. Data as loaded ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Data as loaded: 259 rated trials, test set frozen", { placeholder: "title" });
  const flow = [["308", "PEDro export (RIS), 11 Nov 2026"], ["− 48", "not yet rated by PEDro"], ["− 1", "non-English"], ["259", "eligible: confirmed rating, English"]];
  flow.forEach(([n, l], i) => {
    const y = 1.0 + i * 0.5;
    T(s, n, { x: 0.45, y, w: 0.8, h: 0.4, fontSize: i === 3 ? 20 : 16, bold: true, color: i === 3 ? TEAL : INK, align: "right", valign: "middle" });
    T(s, l, { x: 1.4, y, w: 2.4, h: 0.4, fontSize: 11, color: MUTED, valign: "middle" });
  });
  const sp = [["0", "train"], ["20", "pilot"], ["30", "dev"], ["209", "test"]];
  sp.forEach(([n, l], i) => {
    const x = 0.45 + i * 0.85;
    card(s, x, 3.15, 0.75, 0.75, l === "test" ? TEAL : TINT);
    T(s, n, { x, y: 3.2, w: 0.75, h: 0.4, fontSize: 18, bold: true, align: "center", color: l === "test" ? WHITE : INK });
    T(s, l, { x, y: 3.58, w: 0.75, h: 0.25, fontSize: 10, align: "center", color: l === "test" ? WHITE : MUTED });
  });
  T(s, "Test: 114 of 209 have an abstract in the export.\nFrozen: seed 2026, test-ID SHA-256 f0ce8c2d…\nLicence: PEDro terms of use; abstracts are publisher-copyrighted, so not redistributed.",
    { x: 0.45, y: 4.05, w: 3.5, h: 1.0, fontSize: 10, color: MUTED });
  s.addChart(pres.charts.BAR, [{ name: "Test trials", labels: ["2", "3", "4", "5", "6", "7", "8", "9"], values: [3, 5, 24, 48, 60, 40, 27, 2] }], {
    x: 4.1, y: 0.95, w: 2.6, h: 2.9, barDir: "col", chartColors: [TEAL], showValue: true, dataLabelPosition: "outEnd",
    dataLabelFontSize: 9, dataLabelColor: INK, dataLabelFontFace: "+mn-lt", catAxisLabelFontSize: 10, catAxisLabelColor: MUTED, catAxisLabelFontFace: "+mn-lt",
    valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false,
    showTitle: true, title: "Test set: PEDro total (0–10)", titleFontSize: 11, titleColor: INK, titleFontFace: "+mn-lt",
  });
  T(s, "Median 6. A constant guess is a strong baseline.", { x: 4.1, y: 3.9, w: 2.6, h: 0.5, fontSize: 10, color: MUTED, italic: true });
  card(s, 6.95, 0.95, 2.6, 4.15);
  T(s, "ONE REAL EXAMPLE (TEST)", { x: 7.1, y: 1.05, w: 2.3, h: 0.25, fontSize: 9, bold: true, color: TEAL });
  T(s, "Shi et al. 2024, JMIR mHealth uHealth 12:e56580 (CC BY 4.0)", { x: 7.1, y: 1.32, w: 2.35, h: 0.45, fontSize: 9, color: MUTED });
  T(s, "“All participants were assigned randomly to either the telerehabilitation-based exercise group (TBEG) or the outpatient-based exercise group (OBEG).”",
    { x: 7.1, y: 1.8, w: 2.35, h: 1.1, fontSize: 10, italic: true });
  T(s, [{ text: "Label: 7/10 (confirmed)\n", options: { bold: true, color: INK } },
        { text: "Yes: items 2, 3, 4, 8, 9, 10, 11\nNo: items 5, 6, 7 (blinding)\nItem 1 Yes (not scored)", options: { color: INK } }],
    { x: 7.1, y: 3.0, w: 2.35, h: 1.0, fontSize: 10 });
  T(s, "Item 3 (concealment) is Yes in PEDro, but the abstract never mentions it.", { x: 7.1, y: 4.1, w: 2.35, h: 0.8, fontSize: 9.5, color: ORANGE, bold: true });
  s.addNotes("Data slide.");
}

// ---------- 3. Baseline results ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Baseline results on the frozen test set (n = 209)", { placeholder: "title" });
  const H = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: NAVY } } });
  const hl = { fill: { color: TINT }, bold: true };
  const rows = [
    [H("System"), H("Input"), H("MAE [95% CI]"), H("Bias"), H("Exact"), H("±1"), H("Item acc.")],
    [{ text: "B3 Constant median (6)", options: hl }, { text: "none", options: hl }, { text: "1.07 [0.95, 1.19]", options: hl }, { text: "+0.11", options: hl }, { text: "29%", options: hl }, { text: "71%", options: hl }, { text: "n/a", options: hl }],
    ["B0 Per-item majority", "none", "2.13 [1.95, 2.32]", "+2.11", "13%", "33%", "79%"],
    ["B1 Keyword rules, strict", "title + abstract", "4.21 [4.01, 4.43]", "−4.21", "0.5%", "6%", "56%"],
    ["B2 Keyword + majority", "title + abstract", "2.15 [1.97, 2.34]", "+2.13", "12%", "33%", "78%"],
    [{ text: "LLM zero-shot (gemini-3.8-flash)", options: { color: ORANGE, bold: true } }, "title + abstract", { text: "not run yet: free-tier daily quota", options: { color: ORANGE, italic: true } }, "–", "–", "–", "–"],
  ];
  s.addTable(rows, { x: 0.45, y: 0.95, w: 9.1, colW: [2.4, 1.3, 1.75, 0.75, 0.75, 0.75, 1.4], fontFace: FONT, fontSize: 11, color: INK,
    border: { type: "solid", pt: 0.5, color: LINE }, rowH: 0.33, valign: "middle", margin: [0, 0.08, 0, 0.08] });
  T(s, "Spread: deterministic systems, so 95% CIs come from 5,000 trial-level bootstrap resamples (seed 2026). Item acc. = mean accuracy over scored items 2–11. Abstract-only subset (n = 114): B3 1.07, B1 3.51.",
    { x: 0.45, y: 3.0, w: 9.1, h: 0.4, fontSize: 9.5, color: MUTED });
  T(s, "FIRST LLM SIGNAL · DEV, SAME 20 TRIALS (10 of 30 hit the free-tier daily quota)", { x: 0.45, y: 3.45, w: 9.1, h: 0.25, fontSize: 10, bold: true, color: ORANGE });
  const D = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: MUTED } } });
  s.addTable([[D("System (dev, n = 20)"), D("MAE [95% CI]"), D("Bias")],
    [{ text: "LLM zero-shot, title + abstract", options: { bold: true, color: ORANGE } }, { text: "5.25 [4.35, 6.20]", options: { bold: true, color: ORANGE } }, { text: "−5.25", options: { bold: true, color: ORANGE } }],
    ["B3 constant median", "1.30 [1.00, 1.55]", "−1.20"],
    ["B0 per-item majority", "0.80 [0.45, 1.15]", "+0.80"],
    ["B1 keyword strict", "4.95 [4.25, 5.65]", "−4.95"]],
    { x: 0.45, y: 3.72, w: 5.4, colW: [2.6, 1.8, 1.0], fontFace: FONT, fontSize: 10.5, color: INK, rowH: 0.27,
      border: { type: "solid", pt: 0.5, color: LINE }, valign: "middle", margin: [0, 0.08, 0, 0.08] });
  card(s, 6.05, 3.72, 3.5, 1.38);
  T(s, [{ text: "Item agreement 46.5% (κ 0.16). ", options: { bold: true } },
        { text: "When it says Yes it is right 97% of the time, but it finds only 26% of the Yes items: it follows “no evidence → 0”. The 20 trials are the higher-scoring ones (export order): a first signal, not a test result." }],
    { x: 6.2, y: 3.8, w: 3.2, h: 1.25, fontSize: 9.5, valign: "middle" });
  s.addNotes("Baseline slide.");
}

// ---------- 4. Error analysis ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Error analysis: abstracts do not carry PEDro evidence", { placeholder: "title" });
  T(s, "B1 (keyword, strict) on test: 1,081 item errors", { x: 0.45, y: 0.95, w: 4.2, h: 0.3, fontSize: 12, bold: true, color: TEAL });
  const st = [["98%", "missed Yes\n(1,055 FN, 26 FP)"], ["51%", "from trials with\nno abstract at all"]];
  st.forEach(([n, l], i) => {
    const x = 0.45 + i * 2.15;
    T(s, n, { x, y: 1.3, w: 2.0, h: 0.55, fontSize: 30, bold: true, color: INK });
    T(s, l, { x, y: 1.85, w: 2.0, h: 0.45, fontSize: 10, color: MUTED });
  });
  s.addChart(pres.charts.BAR, [{ name: "Errors", labels: ["Not reported in abstract", "Blinding over-credited", "Mentioned, detail/threshold missing", "Present but missed by rules"], values: [26, 7, 5, 2] }], {
    x: 0.3, y: 2.4, w: 4.4, h: 2.3, barDir: "bar", chartColors: [TEAL], showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 10, dataLabelColor: INK, dataLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 10, catAxisLabelColor: INK, catAxisLabelFontFace: "+mn-lt", catAxisOrientation: "maxMin", valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false,
    showTitle: true, title: "Manual review: random sample of 40 errors", titleFontSize: 11, titleColor: INK, titleFontFace: "+mn-lt",
  });
  const ex = [
    ["Not reported in abstract (26)", "T057, item 3: random assignment stated, concealment never mentioned; PEDro: Yes."],
    ["Blinding over-credited (7)", "T065, items 5–6: title says “triple-blinded”; PEDro: subjects and therapists not blinded."],
    ["Detail or threshold missing (5)", "T195, item 8: “25 of 30 completed” = 83%, below the 85% rule."],
    ["Missed by rules (2)", "T238, item 11: “median and IQR” reported but not in the rule list."],
  ];
  ex.forEach(([h, b], i) => {
    const y = 0.95 + i * 0.83;
    T(s, h, { x: 4.95, y, w: 4.6, h: 0.27, fontSize: 11.5, bold: true });
    T(s, b, { x: 4.95, y: y + 0.27, w: 4.6, h: 0.52, fontSize: 10.5, color: MUTED });
  });
  card(s, 4.95, 4.3, 4.6, 0.8);
  T(s, [{ text: "Suggests: ", options: { bold: true, color: TEAL } },
        { text: "full text is needed. The LLM shows the same pattern on dev: 122 of 123 item errors are missed Yes." }],
    { x: 5.1, y: 4.37, w: 4.3, h: 0.66, fontSize: 11, valign: "middle" });
  s.addNotes("Error analysis slide.");
}

// ---------- 5. Method status ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Method status: pipeline runs end to end, first LLM run done", { placeholder: "title" });
  const cols = [
    ["DONE", TEAL, ["RIS parser, eligibility rules, frozen split", "Four non-LLM baselines (B0–B3)", "Evaluation: MAE, bias, exact, ±1, item acc./F1/κ, trial bootstrap", "LLM zero-shot run on dev: 20 of 30 trials (gemini-3.8-flash)", "One command: ./run_all.sh"]],
    ["NEXT", ORANGE, ["Finish LLM zero-shot on dev + test (paid tier or daily quota)", "Full-text retrieval for dev + test", "Same zero-shot prompt on full text", "Check the “missing → 0” rule against PEDro's own practice"]],
    ["METHOD (PLANNED)", NAVY, ["Models: Gemini 3.8 Flash (primary, all runs); Claude Sonnet 5.5 as a second model on dev", "Two-stage evidence-first: (1) quote evidence per item, (2) decide from quotes", "One controlled change vs. baseline: the evidence step; model, input, criteria, decoding fixed", "Ablation: two-stage without mandatory quotes"]],
  ];
  cols.forEach(([h, c, items], i) => {
    const x = 0.45 + i * 3.07;
    card(s, x, 1.0, 2.9, 3.25);
    T(s, h, { x: x + 0.15, y: 1.1, w: 2.6, h: 0.3, fontSize: 12, bold: true, color: c });
    T(s, items.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < items.length - 1 } })),
      { x: x + 0.15, y: 1.45, w: 2.65, h: 2.75, fontSize: 11, paraSpaceAfter: 5 });
  });
  card(s, 0.45, 4.4, 9.1, 0.7, "FFFFFF");
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.45, y: 4.4, w: 9.1, h: 0.7, rectRadius: 0.08, fill: { color: WHITE }, line: { color: LINE, width: 1 } });
  T(s, [{ text: "First dev numbers (MAE, n = 20 of 30):  ", options: { bold: true } },
        { text: "LLM zero-shot 5.25 · B3 constant 1.30 · B0 majority 0.80 · B1 keyword 4.95 (same 20 trials; 10 blocked by quota)" }],
    { x: 0.6, y: 4.45, w: 8.8, h: 0.6, fontSize: 11.5, valign: "middle" });
  s.addNotes("Method status slide.");
}

// ---------- 6. Plan to the final ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Plan to the final report", { placeholder: "title" });
  const H = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: NAVY } } });
  const rows = [[H("Step"), H("Owner"), H("Date")],
    ["Finish LLM zero-shot on dev + test (abstract)", "Derya", "18 Nov"],
    ["Retrieve full texts for dev + test", "Tansu, Güzin", "28 Nov"],
    ["Full-text preprocessing; zero-shot on full text", "Derya", "5 Dec"],
    ["Two-stage method: tune on dev, freeze", "Derya, Tansu", "12 Dec"],
    ["Test run, ablation, quotation audit", "All", "19 Dec"],
    ["TIDieR: 30 dev trials, full text, two raters, κ", "Tansu, Güzin", "19 Dec"],
    ["Final report draft", "All", "course deadline"]];
  s.addTable(rows, { x: 0.45, y: 1.0, w: 5.6, colW: [3.4, 1.2, 1.0], fontFace: FONT, fontSize: 11.5, color: INK,
    border: { type: "solid", pt: 0.5, color: LINE }, rowH: 0.42, valign: "middle", margin: [0, 0.08, 0, 0.08] });
  const box = [["ABLATION", TEAL, "Two-stage workflow without mandatory quotations. Same model, inputs and decoding. Isolates the evidence requirement."],
               ["BIGGEST RISK", ORANGE, "Full texts unavailable for many test trials. Fallback: keep abstract as the main input; report full text on the accessible subset, paired on the same trials."],
               ["SECOND RISK", NAVY, "The model may have seen PEDro ratings in training. Check: report trials published after the model's cutoff separately."]];
  box.forEach(([h, c, b], i) => {
    const y = 1.0 + i * 1.38;
    card(s, 6.3, y, 3.25, 1.25);
    T(s, h, { x: 6.45, y: y + 0.08, w: 3.0, h: 0.25, fontSize: 11, bold: true, color: c });
    T(s, b, { x: 6.45, y: y + 0.35, w: 3.0, h: 0.85, fontSize: 10.5 });
  });
  note(s, "Dates are the team's proposed schedule.");
  s.addNotes("Plan slide.");
}

// ---------- 7. Summary ----------
{
  const s = pres.addSlide({ masterName: "DARK" });
  s.addImage({ path: LOGO, x: 8.45, y: 0.2, w: 1.15, h: 0.72 });
  T(s, "Where we stand", { x: 0.5, y: 0.5, w: 7, h: 0.6, fontSize: 28, bold: true, color: WHITE });
  const pts = [["259", "trials with confirmed PEDro labels; 209-trial test set frozen"],
               ["1.07", "MAE of a constant guess: the bar the LLM must beat by 0.5"],
               ["5.25", "MAE of a zero-shot LLM on abstracts (dev, 20 trials): the evidence is not there"]];
  pts.forEach(([n, l], i) => {
    const y = 1.45 + i * 0.95;
    T(s, n, { x: 0.5, y, w: 1.5, h: 0.75, fontSize: 32, bold: true, color: MINT, valign: "middle" });
    T(s, l, { x: 2.1, y, w: 6.5, h: 0.75, fontSize: 15, color: WHITE, valign: "middle" });
  });
  T(s, "Thank you. Questions?", { x: 0.5, y: 4.55, w: 6, h: 0.5, fontSize: 20, bold: true, color: WHITE });
  s.addNotes("Closing slide.");
}

// ---------- Appendix: Project Card ----------
function cardSlide(title, fields) {
  const s = pres.addSlide({ masterName: "APPENDIX" });
  s.addText(title, { placeholder: "title" });
  let y = 0.75;
  fields.forEach(([h, body, hgt]) => {
    T(s, h, { x: 0.45, y, w: 9.1, h: 0.24, fontSize: 11, bold: true, color: TEAL });
    T(s, body, { x: 0.45, y: y + 0.25, w: 9.1, h: hgt, fontSize: 9.5 });
    y += 0.25 + hgt + 0.1;
  });
  return s;
}

cardSlide("Appendix A · Project Card (1/4): fields 1–3", [
  ["1 · Title and abstract", "Can large language models reproduce confirmed PEDro scores? An evaluation on telerehabilitation randomized controlled trials.\n" +
   "Rating trial quality with the PEDro scale is slow, expert work. We test whether a large language model (LLM) can reproduce confirmed PEDro ratings. From a PEDro export of 308 telerehabilitation records, 259 trials with confirmed ratings were split into pilot (20), development (30) and a frozen test set (209). Simple baselines set a high bar: predicting the median score (6) for every trial gives a mean absolute error (MAE) of 1.07 (95% CI 0.95–1.19), while keyword rules on abstracts underestimate scores by 4.2 points because most criteria are not reported in abstracts. On 20 development trials a zero-shot LLM reading abstracts scored 5.25 points too low on average (MAE 5.25); full-text results are [Y]; an evidence-first two-stage workflow reaches [Z], with [W]% of its quotations supporting the decision. We release code and an error taxonomy. [Gaps X–W filled after the method runs.]", 1.75],
  ["2 · Research question", "Revised: on a frozen test set of 209 telerehabilitation RCTs with confirmed PEDro ratings, does a zero-shot LLM reproduce the PEDro total with MAE at least 0.5 points lower than a constant-score baseline? No if the paired bootstrap 95% CI of (LLM − constant) MAE is not wholly below −0.5. Changes: test n 250 → 209 (only 259 confirmed ratings); the absolute 1-point margin is replaced because a constant already reaches 1.07; mid-project input is title + abstract until full texts are retrieved. TIDieR secondary question unchanged.", 0.95],
  ["3 · Contributions (testable claims)", "C1. A zero-shot LLM given title + abstract beats the constant baseline by ≥ 0.5 MAE on the frozen test set (refuted if the paired CI is not wholly below −0.5).\n" +
   "C2. For the same model and prompt, full text lowers MAE versus abstract-only on the same trials (paired CI wholly below 0).\n" +
   "C3. The evidence-first two-stage workflow lowers the share of item decisions without a supporting quotation versus the one-call baseline, without raising MAE by more than 0.25.", 0.9],
]);

cardSlide("Appendix A · Project Card (2/4): fields 4–6", [
  ["4 · Related work (how we differ)",
   "[1] Huang et al. LLM-assisted risk-of-bias assessment in RCTs using RoB 2. J Med Internet Res. 2025;27:e70450. doi:10.2196/70450. Differs: RoB 2 domains, not PEDro items or totals.\n" +
   "[2] Lai H, Ge L, Sun M, et al. Assessing the risk of bias in randomized clinical trials with large language models. JAMA Netw Open. 2024;7(5):e2412687. doi:10.1001/jamanetworkopen.2024.12687. Differs: Cochrane RoB tool, no telerehabilitation focus, no constant baseline.\n" +
   "[3] Vidor et al. Assessing the risk of bias of clinical trials with LLMs and ROBUST-RCT. Sci Rep. 2026;16:13723. doi:10.1038/s41598-026-44303-z. Differs: ROBUST-RCT; our reference is a confirmed database label, not study raters.\n" +
   "[4] Maher CG, et al. Reliability of the PEDro scale for rating quality of randomized controlled trials. Phys Ther. 2003;83(8):713–721. Differs: human inter-rater reliability; we use it as the human benchmark for LLM agreement.\n" +
   "[5] de Morton NA. The PEDro scale is a valid measure of the methodological quality of clinical trials: a demographic study. Aust J Physiother. 2009;55(2):129–133. Differs: validates the scale; we test automation.\n" +
   "[6] Hoffmann TC, et al. Better reporting of interventions: TIDieR checklist and guide. BMJ. 2014;348:g1687. Differs: reporting checklist used for our secondary task.", 1.9],
  ["5 · Data", "PEDro Advanced Search, “telerehabilitation” in Abstract & Title, method = clinical trial, RIS export 11 Nov 2026. Licence: PEDro terms of use; abstracts publisher-copyrighted, not redistributed. Counts: 308 → 260 rated (48 not yet rated) → 259 English → train 0 / pilot 20 / dev 30 / test 209 (seed 2026; 114 test trials have abstracts). Labels: PEDro's confirmed item ratings (database raters); we did not re-label PEDro. Example: Shi 2024, JMIR mHealth uHealth 12:e56580, 7/10. TIDieR: the 30 dev trials, rated on full text by two physiotherapists independently, then consensus; first 10 used to calibrate the label guide.", 0.95],
  ["6 · Method and baseline", "Baselines as run: B0 per-item majority, B1 keyword strict, B2 keyword + majority, B3 constant median; LLM zero-shot (gemini-3.8-flash, temperature 0) run on 20 of 30 dev trials; the other 10 and the test set are blocked by the free-tier daily quota (20 requests/day). Method (planned): two-stage evidence-first prompting. The one change: an evidence-quotation stage before the decision; model, input, criteria and decoding fixed. Compute used: CPU < 1 min; 20 API calls. Needed: ≈ 0.5M tokens for abstract runs (dev + test), ≈ 10M tokens for full-text runs; batch API halves cost.", 0.75],
]);

{
  const s = cardSlide("Appendix A · Project Card (3/4): fields 7–9", [
    ["7 · Evaluation protocol (fixed 11 Nov 2026, before any LLM result)", "Primary: PEDro total MAE on the frozen 209-trial test set, first run, temperature 0. Comparison: paired MAE difference vs. B3 constant; smallest real difference 0.5 points. Spread: 5,000 trial-level bootstrap resamples, seed 2026. Secondary: bias, exact and ±1 agreement, per-item accuracy/F1/κ, coverage (failed outputs count as errors), quotation support rate. Stability: 3 repeat runs on dev.", 0.75],
    ["8 · Results so far (test, n = 209; mean with 95% bootstrap CI)", "", 1.5],
    ["9 · Error analysis (B1 on test; 40 errors sampled at random and read manually)", "1,081 item errors: 1,055 missed Yes, 26 false Yes; 555 come from trials with no abstract. Sample of 40: not reported in abstract 26 (T057 item 3, concealment not mentioned); blinding over-credited 7 (T065, “triple-blinded” but subjects not blinded); keyword without required detail or threshold 5 (T195, 25/30 = 83% follow-up < 85%); evidence present but missed by rules 2 (T238, “median and IQR”). Full list: results/error_analysis_B1_test_sample40.csv.", 0.85],
  ]);
  const H = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: NAVY } } });
  s.addTable([[H("System"), H("MAE [95% CI]"), H("Bias"), H("Exact"), H("±1"), H("Item acc.")],
    ["B3 constant median", "1.07 [0.95, 1.19]", "+0.11", "29%", "71%", "n/a"],
    ["B1 keyword strict (title + abstract)", "4.21 [4.01, 4.43]", "−4.21", "0.5%", "6%", "56%"],
    ["LLM zero-shot (title + abstract), test", "not run (quota)", "", "", "", ""],
    ["LLM zero-shot, dev subset n = 20 (B3 on same: 1.30)", "5.25 [4.35, 6.20]", "−5.25", "5%", "5%", "47%"],
    ["LLM zero-shot (full text)", "", "", "", "", ""],
    ["Two-stage evidence-first (full text)", "", "", "", "", ""]],
    { x: 0.45, y: 2.1, w: 9.1, colW: [3.1, 1.8, 1.0, 1.0, 1.0, 1.2], fontFace: FONT, fontSize: 9.5, color: INK, rowH: 0.22,
      border: { type: "solid", pt: 0.5, color: LINE }, valign: "middle", margin: [0, 0.06, 0, 0.06] });
}

cardSlide("Appendix A · Project Card (4/4): fields 10–12", [
  ["10 · Research lead section: Tansu Birinci Olgun", "Recent papers: Huang et al. 2025 (RoB 2, JMIR) and Lai et al. 2024 (RoB, JAMA Netw Open) evaluate LLMs on risk-of-bias tools; we differ by targeting PEDro item ratings and totals, using confirmed database labels as the reference, telerehabilitation trials, and a constant-score baseline. Vidor et al. 2026 uses ROBUST-RCT with study raters. Ablation: two-stage workflow without mandatory quotations (same model, inputs, decoding), compared by paired MAE and unsupported-decision rate. Published-baseline comparison: LLM–database agreement versus human inter-rater reliability for PEDro (Maher et al. 2003).", 1.05],
  ["11 · Plan and risk", "Steps, owners, dates: LLM zero-shot dev + test (Derya, 14 Nov); full-text retrieval (Tansu, Güzin, 28 Nov); full-text zero-shot (Derya, 5 Dec); two-stage method frozen on dev (Derya, Tansu, 12 Dec); test run, ablation, quote audit (all, 19 Dec); TIDieR on the 30 dev trials, two independent raters on full text, κ and consensus, LLM compared on the same trials (Tansu, Güzin, 19 Dec). Biggest risk: full texts unavailable; fallback: abstract stays the main input, full text reported on the accessible paired subset. Second risk: training-data exposure; check trials published after the model cutoff. Response to proposal feedback: [TEAM TO ADD].", 1.05],
  ["12 · Reproducibility", "Repository: [GITHUB LINK TO ADD]. One command: ./run_all.sh reproduces field 8 (non-LLM rows) from data/raw/PEDro_11112026.ris (SHA-256 195e6f66…). Seeds: split 2026, bootstrap 2026; LLM temperature 0. Versions: Python 3.13, standard library only for baselines; anthropic, openai or google-genai SDK for LLM runs. Roles: Tansu (lead, clinical criteria, related work), Güzin (clinical review, full-text retrieval, TIDieR), Derya (data pipeline, baselines, evaluation, API). AI tools: Claude assisted code and slides; ChatGPT/Codex assisted the proposal; all outputs checked by the team.", 1.05],
]);

const out = path.join(__dirname, "Team21_MidProject.pptx");
pres.writeFile({ fileName: out }).then(() => console.log("wrote", out));
