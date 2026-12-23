// Team 21 final deck. node slides/build_final.js -> slides/Team21_Final.pptx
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
pres.title = "Team 21 Final: Can an AI model reproduce PEDro scores?";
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

const H = (t, c) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: c || NAVY } } });
const TB = { fontFace: FONT, color: INK, border: { type: "solid", pt: 0.5, color: LINE }, valign: "middle", margin: [0, 0.08, 0, 0.08] };
const bullets = (s, items, o) => T(s, items.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < items.length - 1 } })), Object.assign({ fontSize: 11.5, paraSpaceAfter: 5 }, o));
const arrow = (s, x1, y1, x2, y2) => s.addShape(pres.shapes.LINE, { x: x1, y: y1, w: x2 - x1, h: y2 - y1, line: { color: MUTED, width: 1.5, endArrowType: "triangle" } });

// ---------- 1. Title + RQ ----------
{
  const s = pres.addSlide({ masterName: "DARK" });
  T(s, "TEAM 21 · PHYSIOS   |   CSE 484/654 NLP · FINAL PROJECT · DEC 2026", { x: 0.5, y: 0.3, w: 7.5, h: 0.3, fontSize: 10, color: MINT, bold: true, charSpacing: 1 });
  s.addImage({ path: LOGO, x: 8.45, y: 0.18, w: 1.15, h: 0.72 });
  T(s, "Can an AI model give the same PEDro score as the experts?", { x: 0.5, y: 0.7, w: 8.0, h: 0.9, fontSize: 26, bold: true, color: WHITE, valign: "middle" });
  T(s, "Tansu Birinci Olgun (research lead) · Güzin Kaya Aytutuldu · Derya Uysal", { x: 0.5, y: 1.62, w: 8.5, h: 0.3, fontSize: 12, color: "C9D9DE" });
  card(s, 0.5, 2.05, 4.45, 2.75, "1F4253");
  T(s, "OUR QUESTION", { x: 0.7, y: 2.18, w: 4.1, h: 0.25, fontSize: 10, bold: true, color: MINT });
  T(s, "An AI model reads the abstract of a telerehabilitation trial. Is its PEDro score clearly closer to the real score than simply guessing “6” for every trial?",
    { x: 0.7, y: 2.5, w: 4.1, h: 2.2, fontSize: 15, color: WHITE });
  card(s, 5.15, 2.05, 4.35, 2.75, "2A5566");
  T(s, "ANSWER: NO", { x: 5.35, y: 2.18, w: 4.0, h: 0.4, fontSize: 20, bold: true, color: "F2B591" });
  T(s, "The AI was about 5 points off.\nGuessing “6” was about 1 point off.",
    { x: 5.35, y: 2.75, w: 4.0, h: 1.0, fontSize: 15, color: WHITE, bold: true });
  T(s, "Based on 26 tuning trials. The AI could not run on the test set because of the free API limit.",
    { x: 5.35, y: 3.85, w: 4.0, h: 0.8, fontSize: 11, color: "C9D9DE", italic: true });
  s.addNotes("Title and research question.");
}

// ---------- 2. Motivation + related work ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Why it matters", { placeholder: "title" });
  card(s, 0.45, 1.0, 4.3, 4.1);
  T(s, "THE PROBLEM", { x: 0.65, y: 1.1, w: 3.9, h: 0.3, fontSize: 12, bold: true, color: TEAL });
  bullets(s, ["PEDro scores show how trustworthy a physiotherapy trial is.",
              "Experts rate every trial by hand. This is slow.",
              "If an AI could do it, experts would only need to check."],
          { x: 0.65, y: 1.5, w: 3.95, h: 3.4, fontSize: 14, paraSpaceAfter: 8 });
  T(s, "CLOSEST WORK", { x: 5.0, y: 1.0, w: 4.5, h: 0.3, fontSize: 12, bold: true, color: TEAL });
  T(s, "Huang 2025 · Lai 2024 · Vidor 2026: AI models rate the risk of bias in medical trials.", { x: 5.0, y: 1.35, w: 4.55, h: 0.8, fontSize: 13 });
  card(s, 5.0, 2.4, 4.55, 2.7);
  T(s, "WHAT IS NEW IN OUR WORK", { x: 5.2, y: 2.5, w: 4.2, h: 0.3, fontSize: 12, bold: true, color: ORANGE });
  bullets(s, ["PEDro scores, not risk-of-bias tools", "Telerehabilitation trials", "Compared with a very simple guess"],
          { x: 5.2, y: 2.9, w: 4.2, h: 2.1, fontSize: 14, paraSpaceAfter: 8 });
  s.addNotes("Motivation and related work.");
}

// ---------- 3. Data ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Our data: 259 trials with an expert PEDro score", { placeholder: "title" });
  T(s, "We exported 308 telerehabilitation trials from PEDro. 259 have a confirmed score and are in English.", { x: 0.45, y: 1.0, w: 4.2, h: 0.9, fontSize: 13 });
  const sp = [["20", "practice"], ["30", "tuning"], ["209", "final test"]];
  sp.forEach(([n, l], i) => {
    const x = 0.45 + i * 1.4; const t = l === "final test";
    card(s, x, 2.05, 1.25, 0.95, t ? TEAL : TINT);
    T(s, n, { x, y: 2.12, w: 1.25, h: 0.5, fontSize: 22, bold: true, align: "center", color: t ? WHITE : INK });
    T(s, l, { x, y: 2.6, w: 1.25, h: 0.3, fontSize: 11, align: "center", color: t ? WHITE : MUTED });
  });
  T(s, "The test set is locked: we never used it to tune anything.\nWe do not train the AI.\nAbstracts are copyrighted, so we do not share them.",
    { x: 0.45, y: 3.25, w: 4.2, h: 1.3, fontSize: 11.5, color: MUTED });
  card(s, 4.9, 1.0, 4.65, 4.1);
  T(s, "ONE REAL EXAMPLE", { x: 5.1, y: 1.1, w: 4.3, h: 0.25, fontSize: 11, bold: true, color: TEAL });
  T(s, "Shi et al. 2024 (open access)", { x: 5.1, y: 1.4, w: 4.3, h: 0.3, fontSize: 10.5, color: MUTED });
  T(s, "“All participants were assigned randomly to either the telerehabilitation group or the outpatient group.”",
    { x: 5.1, y: 1.8, w: 4.3, h: 1.0, fontSize: 13, italic: true });
  T(s, "PEDro score: 7 / 10", { x: 5.1, y: 2.95, w: 4.3, h: 0.4, fontSize: 16, bold: true });
  T(s, "Experts say allocation was hidden. The abstract never says this. They found it in the full paper.", { x: 5.1, y: 3.45, w: 4.3, h: 1.2, fontSize: 12.5, color: ORANGE, bold: true });
  s.addNotes("Data slide.");
}

// ---------- 4. Method and baseline ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Method: only one thing changes, who reads the abstract", { placeholder: "title" });
  card(s, 0.45, 1.6, 2.2, 1.6);
  T(s, "SAME INPUT", { x: 0.6, y: 1.7, w: 1.9, h: 0.25, fontSize: 10.5, bold: true, color: TEAL });
  T(s, "Title + abstract\n+ the 11 PEDro questions", { x: 0.6, y: 2.0, w: 1.95, h: 1.1, fontSize: 12.5 });
  arrow(s, 2.7, 2.1, 3.3, 1.5); arrow(s, 2.7, 2.7, 3.3, 3.3);
  card(s, 3.35, 1.0, 3.0, 1.15, "EEF2F3");
  T(s, "BASELINE: keyword search", { x: 3.5, y: 1.08, w: 2.8, h: 0.25, fontSize: 11.5, bold: true, color: MUTED });
  T(s, "“Yes” only if a keyword is found in the text.", { x: 3.5, y: 1.4, w: 2.75, h: 0.7, fontSize: 12 });
  card(s, 3.35, 2.75, 3.0, 1.15, "FBE7DE");
  T(s, "OUR METHOD: AI model", { x: 3.5, y: 2.83, w: 2.8, h: 0.25, fontSize: 11.5, bold: true, color: ORANGE });
  T(s, "Gemini 3.8 Flash reads the text and answers each question with a quote.", { x: 3.5, y: 3.15, w: 2.75, h: 0.7, fontSize: 12 });
  arrow(s, 6.4, 1.55, 7.0, 2.2); arrow(s, 6.4, 3.3, 7.0, 2.6);
  card(s, 7.05, 1.7, 2.5, 1.4);
  T(s, "SAME OUTPUT", { x: 7.2, y: 1.8, w: 2.2, h: 0.25, fontSize: 10.5, bold: true, color: TEAL });
  T(s, "11 yes/no answers → a score from 0 to 10", { x: 7.2, y: 2.1, w: 2.25, h: 0.95, fontSize: 12.5 });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.45, y: 4.2, w: 9.1, h: 0.85, rectRadius: 0.08, fill: { color: WHITE }, line: { color: LINE, width: 1 } });
  T(s, [{ text: "The target to beat: ", options: { bold: true } }, { text: "guess “6” for every trial, without reading anything." }],
    { x: 0.6, y: 4.25, w: 8.8, h: 0.75, fontSize: 14, valign: "middle" });
  s.addNotes("Method and baseline.");
}

// ---------- 5. Evaluation setup ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("How we measure (decided before we saw any AI result)", { placeholder: "title" });
  const rows = [
    ["Main measure", "Average error: how many points the score is off (MAE). Lower is better."],
    ["Uncertainty", "5,000 random resamples of the trials (bootstrap, seed 2026) give a 95% range."],
    ["Real difference", "At least 0.5 points, and the whole 95% range must agree."],
    ["Fair test", "Test set locked; same trials for every method; AI temperature 0."],
  ];
  rows.forEach(([h, b], i) => {
    const y = 1.05 + i * 1.0;
    card(s, 0.45, y, 2.6, 0.82);
    T(s, h, { x: 0.6, y, w: 2.4, h: 0.82, fontSize: 14, bold: true, color: TEAL, valign: "middle" });
    T(s, b, { x: 3.25, y, w: 6.3, h: 0.82, fontSize: 14, valign: "middle" });
  });
  s.addNotes("Evaluation setup.");
}

// ---------- 6. Main results ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Main result: the AI is clearly worse than a simple guess", { placeholder: "title" });
  const hl = { fill: { color: TINT }, bold: true };
  s.addTable([[H("Method"), H("Average error, test set\n(209 trials, 95% range)"), H("Average error, tuning set\n(26 trials, 95% range)")],
    [{ text: "Guess “6” for every trial", options: hl }, { text: "1.07 (0.95–1.19)", options: hl }, { text: "1.12 (0.85–1.38)", options: hl }],
    ["Keyword search (baseline)", "4.21 (4.01–4.43)", "4.77 (4.19–5.38)"],
    [{ text: "AI model (our method)", options: { bold: true, color: ORANGE } }, { text: "not run: free API limit", options: { italic: true, color: ORANGE } }, { text: "5.15 (4.42–5.88)", options: { bold: true, color: ORANGE } }]],
    Object.assign({ x: 0.45, y: 1.0, w: 9.1, colW: [3.3, 2.9, 2.9], fontSize: 13, rowH: 0.48 }, TB));
  card(s, 0.45, 3.35, 9.1, 1.7);
  T(s, "4 points worse", { x: 0.7, y: 3.5, w: 3.2, h: 0.7, fontSize: 30, bold: true, color: ORANGE });
  T(s, "than guessing “6”. The whole 95% range is far above zero, so this is a real difference.", { x: 0.7, y: 4.2, w: 3.3, h: 0.8, fontSize: 12 });
  T(s, [{ text: "And compared with keywords? ", options: { bold: true } }, { text: "The AI is not better. It is about the same, slightly worse." }],
    { x: 4.4, y: 3.55, w: 4.9, h: 0.7, fontSize: 13 });
  T(s, "4 of the 30 tuning trials could not run because of the API limit.", { x: 4.4, y: 4.3, w: 4.9, h: 0.7, fontSize: 10.5, color: MUTED, italic: true });
  s.addNotes("Main results.");
}

// ---------- 7. Ablation + published comparison ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Two extra checks (research lead)", { placeholder: "title" });
  card(s, 0.45, 1.0, 4.45, 4.1);
  T(s, "1. WHAT IF WE REMOVE THE ABSTRACT?", { x: 0.65, y: 1.1, w: 4.1, h: 0.3, fontSize: 12, bold: true, color: TEAL });
  s.addChart(pres.charts.BAR, [{ name: "Average error", labels: ["Title only", "Title + abstract", "Guess “6”"], values: [6.8, 4.1, 1.1] }], {
    x: 0.55, y: 1.5, w: 4.25, h: 2.3, barDir: "bar", chartColors: [ORANGE, TEAL, MUTED], showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 12, dataLabelColor: INK, dataLabelFontFace: "+mn-lt", dataLabelFormatCode: "0.0",
    catAxisLabelFontSize: 12, catAxisLabelColor: INK, catAxisLabelFontFace: "+mn-lt", catAxisOrientation: "maxMin", valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false,
    showTitle: true, title: "AI average error (points)", titleFontSize: 11, titleColor: MUTED, titleFontFace: "+mn-lt",
  });
  T(s, "The abstract helps, but it is not enough.", { x: 0.65, y: 4.0, w: 4.1, h: 0.9, fontSize: 13, bold: true });
  card(s, 5.1, 1.0, 4.45, 4.1);
  T(s, "2. HOW DO HUMAN EXPERTS DO?", { x: 5.3, y: 1.1, w: 4.1, h: 0.3, fontSize: 12, bold: true, color: TEAL });
  T(s, "Agreement on single PEDro items (κ, 1 = perfect)", { x: 5.3, y: 1.45, w: 4.1, h: 0.3, fontSize: 11, color: MUTED });
  const bars = [["Two human experts", "0.36 – 0.80", TEAL], ["AI vs. experts", "0.16", ORANGE]];
  bars.forEach(([h, v, c], i) => {
    const y = 1.9 + i * 0.95;
    T(s, h, { x: 5.3, y, w: 2.2, h: 0.7, fontSize: 13, valign: "middle" });
    T(s, v, { x: 7.5, y, w: 1.9, h: 0.7, fontSize: 24, bold: true, color: c, valign: "middle" });
  });
  T(s, "The AI is far below human experts. (Human data: Maher et al. 2003, 120 trials.)", { x: 5.3, y: 3.95, w: 4.1, h: 0.9, fontSize: 12 });
  s.addNotes("Ablation and published comparison, presented by the research lead.");
}

// ---------- 8. Error analysis ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Why the AI is wrong: the evidence is not in the text", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [{ name: "Errors", labels: ["No abstract at all", "Not written in the abstract", "Other"], values: [77, 67, 12] }], {
    x: 0.3, y: 0.95, w: 4.6, h: 3.0, barDir: "bar", chartColors: [TEAL], showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 12, dataLabelColor: INK, dataLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 11.5, catAxisLabelColor: INK, catAxisLabelFontFace: "+mn-lt", catAxisOrientation: "maxMin", valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false,
    showTitle: true, title: "All 156 AI mistakes, grouped", titleFontSize: 11.5, titleColor: INK, titleFontFace: "+mn-lt",
  });
  const ex = [
    ["No abstract at all (77)", "The AI only saw the title, so it said “No” to almost everything."],
    ["Not written in the abstract (67)", "The abstract says “randomized”, but not that allocation was hidden."],
    ["Other (12)", "Unclear wording such as “single-blind”, and one wrong abstract in PEDro."],
  ];
  ex.forEach(([h, b], i) => {
    const y = 1.0 + i * 0.95;
    T(s, h, { x: 5.1, y, w: 4.45, h: 0.3, fontSize: 13, bold: true });
    T(s, b, { x: 5.1, y: y + 0.32, w: 4.45, h: 0.55, fontSize: 12, color: MUTED });
  });
  card(s, 0.45, 4.1, 9.1, 1.0);
  T(s, [{ text: "155 of 156 mistakes are a “No” where experts said “Yes”. ", options: { bold: true, color: TEAL } },
        { text: "The AI does not make things up. The keyword search did: it said “Yes” to blinding too easily." }],
    { x: 0.6, y: 4.15, w: 8.8, h: 0.9, fontSize: 12.5, valign: "middle" });
  s.addNotes("Error analysis.");
}

// ---------- 9. Secondary task: TIDieR ----------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Second task: how clearly do trials describe the treatment?", { placeholder: "title" });
  T(s, "Our two physiotherapists rated 40 trials on the 12 TIDieR items, each on their own, from the full paper.", { x: 0.45, y: 0.95, w: 9.1, h: 0.4, fontSize: 13, color: MUTED });
  const st = [["Good", "agreement between the two experts on the total score (ICC 0.76)"], ["71%", "of the treatment description is complete, on average"]];
  st.forEach(([n, l], i) => {
    const x = 0.45 + i * 2.4;
    card(s, x, 1.5, 2.25, 1.9);
    T(s, n, { x: x + 0.15, y: 1.6, w: 2.0, h: 0.7, fontSize: 30, bold: true, color: TEAL });
    T(s, l, { x: x + 0.15, y: 2.35, w: 2.0, h: 1.0, fontSize: 12 });
  });
  s.addChart(pres.charts.BAR, [{ name: "Not reported", labels: ["Modifications", "How well: actual", "Tailoring", "Who provided"], values: [34, 7, 3, 2] }], {
    x: 5.2, y: 1.45, w: 4.4, h: 2.2, barDir: "bar", chartColors: [ORANGE], showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 12, dataLabelColor: INK, dataLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 11.5, catAxisLabelColor: INK, catAxisLabelFontFace: "+mn-lt", catAxisOrientation: "maxMin", valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false,
    showTitle: true, title: "Trials that do not report the item (of 40)", titleFontSize: 11, titleColor: INK, titleFontFace: "+mn-lt",
  });
  card(s, 0.45, 3.7, 9.1, 1.4);
  T(s, [{ text: "Main finding: ", options: { bold: true, color: TEAL } },
        { text: "most trials never say whether the treatment was changed during the study. The experts mostly disagree only between “complete” and “partial”. Next: let the AI rate TIDieR from the full paper." }],
    { x: 0.6, y: 3.75, w: 8.8, h: 1.3, fontSize: 13, valign: "middle" });
  s.addNotes("TIDieR secondary task.");
}

// ---------- 10. Conclusion ----------
{
  const s = pres.addSlide({ masterName: "DARK" });
  s.addImage({ path: LOGO, x: 8.45, y: 0.18, w: 1.15, h: 0.72 });
  T(s, "Conclusion", { x: 0.5, y: 0.35, w: 7.5, h: 0.6, fontSize: 28, bold: true, color: WHITE });
  T(s, "ANSWER", { x: 0.5, y: 1.15, w: 4.3, h: 0.25, fontSize: 11, bold: true, color: MINT });
  T(s, "No. From the abstract alone, the AI cannot give PEDro scores. It needs the full paper.",
    { x: 0.5, y: 1.45, w: 4.3, h: 1.2, fontSize: 16, color: WHITE, bold: true });
  T(s, "WHAT WE LEARNED", { x: 0.5, y: 2.8, w: 4.3, h: 0.25, fontSize: 11, bold: true, color: MINT });
  T(s, "The AI does not invent evidence. It misses evidence that the abstract does not contain.",
    { x: 0.5, y: 3.1, w: 4.3, h: 1.0, fontSize: 13, color: WHITE });
  T(s, "LIMITATIONS", { x: 5.2, y: 1.15, w: 4.3, h: 0.25, fontSize: 11, bold: true, color: MINT });
  T(s, ["No test-set AI run (API limit)", "Only 26 tuning trials", "Abstract only, one AI model"].map((t, k, a) => ({ text: t, options: { bullet: true, breakLine: k < a.length - 1 } })),
    { x: 5.2, y: 1.45, w: 4.3, h: 1.3, fontSize: 13, color: WHITE, paraSpaceAfter: 4 });
  T(s, "NEXT", { x: 5.2, y: 2.8, w: 4.3, h: 0.25, fontSize: 11, bold: true, color: MINT });
  T(s, "Give the AI the full papers of our 40 expert-rated trials, for PEDro and TIDieR.",
    { x: 5.2, y: 3.1, w: 4.3, h: 1.0, fontSize: 13, color: WHITE });
  T(s, "Thank you. Questions?", { x: 0.5, y: 4.7, w: 6, h: 0.45, fontSize: 20, bold: true, color: WHITE });
  s.addNotes("Conclusion.");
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
const ABSTRACT = "Rating trial quality with the PEDro scale takes expert time. We tested whether a zero-shot large language model (Gemini 3.8 Flash) reading a trial's title and abstract can reproduce confirmed PEDro scores for telerehabilitation randomized trials. From a PEDro export of 308 records, 259 trials with confirmed ratings were split into pilot (20), development (30) and a frozen test set (209). Guessing the median score (6) for every trial gave a mean absolute error (MAE) of 1.07 points on the test set. On 26 development trials, the model's MAE was 5.15 (95% CI 4.42–5.88), 4.04 points worse than guessing 6 (95% CI 3.35–4.69); its item agreement with PEDro was κ = 0.16, below published human reliability. Nearly all errors (155/156) were missed “Yes” items whose evidence was not in the abstract. Full texts are needed. The test-set model run could not be completed because of API limits.";
appSlide("Appendix A1 · Abstract", [["Can an AI model reproduce expert PEDro scores for telerehabilitation trials?", ABSTRACT, 2.9, 13],
  ["Word count", String(ABSTRACT.split(/\s+/).length) + " words", 0.3]]);

{
  const s = appSlide("Appendix A2 · Full results (every system and setting run)", []);
  s.addTable([[H("System"), H("Split"), H("n"), H("MAE [95% CI]"), H("Bias"), H("Exact"), H("±1"), H("Item acc. 2–11")],
    ["Guess median (6)", "test", "209", "1.07 [0.95, 1.19]", "+0.11", "29%", "71%", "–"],
    ["Most common answer per item", "test", "209", "2.13 [1.95, 2.32]", "+2.11", "13%", "33%", "79%"],
    ["Keyword rules, strict", "test", "209", "4.21 [4.01, 4.43]", "−4.21", "0.5%", "6%", "56%"],
    ["Keyword + most common", "test", "209", "2.15 [1.97, 2.34]", "+2.13", "12%", "33%", "78%"],
    ["Guess median (6), abstract subset", "test", "114", "1.07", "", "", "", "–"],
    ["Keyword strict, abstract subset", "test", "114", "3.51", "", "", "", ""],
    ["AI zero-shot (Gemini 3.8 Flash)", "test", "0", "not run (API limit)", "", "", "", ""],
    ["Guess median (6)", "dev", "30", "1.23 [0.97, 1.53]", "−0.50", "17%", "67%", "–"],
    ["Most common answer per item", "dev", "30", "1.50 [1.00, 2.00]", "+1.50", "27%", "60%", ""],
    ["Keyword rules, strict", "dev", "30", "4.47 [3.87, 5.10]", "−4.47", "0%", "3%", ""],
    ["Keyword + most common", "dev", "30", "1.50 [1.00, 2.00]", "+1.50", "27%", "60%", ""],
    ["AI zero-shot (Gemini 3.8 Flash)", "dev", "26", "5.15 [4.42, 5.88]", "−5.15", "4%", "4%", "48% (κ 0.16)"],
    ["  same 26: guess 6 / most common / keyword", "dev", "26", "1.12 / 1.12 / 4.77", "", "", "", ""],
    ["  AI − guess 6 / AI − keyword (paired)", "dev", "26", "+4.04 [3.35, 4.69] / +0.38 [0.00, 0.73]", "", "", "", ""],
    ["  AI, abstract available / title only", "dev", "16 / 10", "4.12 [3.31, 4.88] / 6.80", "", "", "", "κ 0.27 (abstract)"],
    ["TIDieR, rater vs rater, first 10 trials", "dev", "10", "total ICC 0.90", "", "66% items", "", "weighted κ 0.58"],
    ["TIDieR, rater vs rater, all independent", "mixed", "40", "total ICC 0.76", "", "71% items", "", "weighted κ 0.58"]],
    Object.assign({ x: 0.45, y: 0.75, w: 9.1, colW: [2.9, 0.55, 0.6, 1.9, 0.65, 0.75, 0.55, 1.2], fontSize: 8, rowH: 0.22 }, TB));
  T(s, "Settings: AI prompt = 11 PEDro criteria + “answer 1 only if clearly satisfied”; temperature 0; max output 2,000 tokens; JSON with decision + quote per item; up to 3 attempts per trial. Spread: 5,000 trial-level bootstrap resamples, seed 2026. Compute: CPU only, < 1 minute for all non-AI systems; 26 successful AI calls on the free Gemini tier (4 trials not run: 20-requests/day limit and repeated 503 “high demand” errors). AI vs PEDro total-score ICC 0.01; Yes-precision 98% (44/45), Yes-recall 25% (44/179); cost $0.",
    { x: 0.45, y: 4.72, w: 8.6, h: 0.55, fontSize: 8.5 });
}

appSlide("Appendix A3 · Changes since the mid-project", [
  ["Question", "Unchanged from the mid-project version (beat a constant guess by ≥ 0.5 MAE). The test-set answer is missing because the AI test run was not completed.", 0.45],
  ["Data", "Same frozen split. AI run on 26 of 30 dev trials (4 low-scoring trials not run). Found one PEDro record (T060) whose abstract belongs to another trial; kept and reported as an error category.", 0.45],
  ["Method", "Model fixed to Gemini 3.8 Flash (Gemini 2.5 Flash is no longer available to new users). The two-step “quote, then decide” method and the full-text runs were not done: the free API allows 20 requests per day and we did not receive paid access in time. Claude Sonnet 5.5 comparison not run.", 0.65],
  ["TIDieR", "20 more trials added (pilot split), giving 40 trials rated by both physiotherapists. Rater 2's first attempt at the new trials was in a file that also showed rater 1's labels, so it was repeated blind; only the blind ratings are reported. 139 disagreements go to consensus.", 0.6],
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
  ["Repository", "https://github.com/deryaauysl/Physios-NLP-Project. The raw PEDro export and abstracts are not committed (copyright); place data/raw/PEDro_11112026.ris (SHA-256 195e6f66…) to reproduce.", 0.45],
  ["One command (main results table, non-AI rows)", "./run_all.sh   → rebuilds data, frozen split, all baselines and results/results_test_all.csv", 0.3],
  ["AI rows", "export GEMINI_API_KEY=…;  python3 src/llm_baseline.py --provider gemini --model gemini-3.8-flash --split dev   then   python3 src/evaluate.py --split dev", 0.45],
  ["Seeds", "Split 2026 · bootstrap 2026 · AI temperature 0", 0.3],
  ["Versions", "Python 3.12; baselines and evaluation use the standard library only; google-genai ≥ 1.0 for the AI runs.", 0.3],
  ["Files", "src/prepare_data.py, baselines.py, llm_baseline.py, evaluate.py; results/error_analysis_LLM_dev26_all156.csv; annotation/ (TIDieR workbooks).", 0.45],
]);

appSlide("Appendix A6 · Contributions and AI use", [
  ["Tansu Birinci Olgun (research lead)", "Research question and clinical framing, PEDro/TIDieR criteria, related work, TIDieR rater (40 trials), ablation and published-comparison section.", 0.45],
  ["Güzin Kaya Aytutuldu", "Clinical review, TIDieR rater, full-text retrieval, interpretation of results.", 0.35],
  ["Derya Uysal", "Data pipeline, frozen split, baselines, AI runs, evaluation and bootstrap, error analysis, slides.", 0.35],
  ["AI tools", "Claude (Anthropic): code drafting, analysis scripts, error categorisation support, slides and text editing. ChatGPT/Codex: proposal drafting. Gemini 3.8 Flash: the system under test. All outputs were checked by the team.", 0.6],
]);

const out = path.join(__dirname, "Team21_Final.pptx");
pres.writeFile({ fileName: out }).then(() => console.log("wrote", out));
