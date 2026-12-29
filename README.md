# Physios – NLP Project
### Can an AI model give the same PEDro score as the experts?

**Team 21 (Physios)** · CSE 484/654 Natural Language Processing · Gebze Technical University · Fall 2026
Tansu Birinci Olgun (research lead) · Güzin Kaya Aytutuldu · Derya Uysal

📊 Final presentation: [`slides/Team21_Final.pdf`](slides/Team21_Final.pdf)

🖥️ Demo (offline, recorded AI answers): download [`demo/index.html`](demo/index.html) and open it in a browser. Guide: [`demo/README.md`](demo/README.md)

![Demo: trial T015](demo/screenshot.png)

---

## TL;DR

A zero-shot LLM (Gemini 3.8 Flash) read the title and abstract of telerehabilitation trials and answered the 11
PEDro items. **Answer: No.** Its score was about **5 points off**. Guessing "6" for every trial was about **1 point off**.
Almost all of its errors were missed "Yes" answers, because the evidence was in the full paper and not in the abstract.

**Update, Dec 2026:** with the full paper instead of the abstract, the error fell to 0.8 points on 40 trials. See
[Run 2](#run-2-dec-2026-paid-api-test-set-and-full-texts).

## Abstract

Rating trial quality with the PEDro scale takes expert time. We tested whether a zero-shot large language model
(Gemini 3.8 Flash) reading a trial's title and abstract can reproduce confirmed PEDro scores for telerehabilitation
randomized trials. From a PEDro export of 308 records, 259 trials with confirmed ratings were split into pilot (20),
development (30) and a frozen test set (209). Guessing the median score (6) for every trial gave a mean absolute
error (MAE) of 1.07 points on the test set. On 26 development trials, the model's MAE was 5.15 (95% CI 4.42–5.88),
4.04 points worse than guessing 6 (95% CI 3.35–4.69). Its item agreement with PEDro was κ = 0.16, below published
human reliability. Nearly all errors (155/156) were missed "Yes" items whose evidence was not in the abstract.
Full texts are needed. The test-set model run could not be completed because of API limits.

## Why it matters

- PEDro scores show how trustworthy a physiotherapy trial is. Experts rate every trial by hand, which is slow.
- If an AI could do it, experts would only need to check its answers.
- Closest work (Huang 2025, Lai 2024, Vidor 2026) uses LLMs for **risk-of-bias** tools. What is new here:
  **PEDro scores**, **telerehabilitation trials**, and a comparison against a very simple guess.

## Data

| | trials |
|---|---|
| PEDro Advanced Search export ("telerehabilitation", clinical trial, 11 Nov 2026) | 308 |
| Confirmed PEDro score, English | **259** |
| → pilot / development (tuning) / **frozen test** | 20 / 30 / **209** |

- The test set is locked and was never used for tuning. The AI is not trained.
- The split is frozen with seed 2026. `data/split_manifest.json` holds the SHA-256 of the test IDs.
- Abstracts are copyrighted, so the raw export is **not** in this repository (see [Reproduce](#reproduce)). The demo page
  shows the abstracts and short quotes of the 40 full-text trials.

## Method

Only one thing changes: who reads the abstract.

```
                 ┌─ Baseline: keyword rules ("Yes" only if a keyword is found) ─┐
Title + abstract ┤                                                               ├─> 11 yes/no answers -> score 0–10
+ 11 PEDro items └─ Our method: Gemini 3.8 Flash answers each item with a quote ─┘
```

**The target to beat:** guess "6" for every trial, without reading anything.

**Measurement (fixed before any AI result was seen)**
- Main measure: mean absolute error (MAE) of the total score. Lower is better.
- Uncertainty: 5,000 trial-level bootstrap resamples (seed 2026) give a 95% CI.
- A real difference needs at least 0.5 points, and the whole 95% CI must agree.
- Fair test: locked test set, the same trials for every method, AI temperature 0.

## Results

| Method | MAE, test (209 trials) | MAE, dev (26 trials) |
|---|---|---|
| Guess "6" for every trial | **1.07** (0.95–1.19) | **1.12** (0.85–1.38) |
| Keyword search (baseline) | 4.21 (4.01–4.43) | 4.77 (4.19–5.38) |
| AI model, Gemini 3.8 Flash | *not run: free API limit* | 5.15 (4.42–5.88) |

The AI is **4.04 points worse** than guessing "6" (paired 95% CI 3.35–4.69). It is about the same as keyword search,
slightly worse (+0.38, CI 0.00–0.73). 4 of the 30 dev trials could not run because of the API limit.

<details>
<summary>Full results table (every system and setting)</summary>

| System | Split | n | MAE [95% CI] | Bias | Exact | ±1 | Item acc. 2–11 |
|---|---|---|---|---|---|---|---|
| Guess median (6) | test | 209 | 1.07 [0.95, 1.19] | +0.11 | 29% | 71% | – |
| Most common answer per item | test | 209 | 2.13 [1.95, 2.32] | +2.11 | 13% | 33% | 79% |
| Keyword rules, strict | test | 209 | 4.21 [4.01, 4.43] | −4.21 | 0.5% | 6% | 56% |
| Keyword + most common | test | 209 | 2.15 [1.97, 2.34] | +2.13 | 12% | 33% | 78% |
| Guess median (6), abstract subset | test | 114 | 1.07 | | | | – |
| Keyword strict, abstract subset | test | 114 | 3.51 | | | | |
| AI zero-shot (Gemini 3.8 Flash) | test | 0 | not run (API limit) | | | | |
| Guess median (6) | dev | 30 | 1.23 [0.97, 1.53] | −0.50 | 17% | 67% | – |
| Most common answer per item | dev | 30 | 1.50 [1.00, 2.00] | +1.50 | 27% | 60% | |
| Keyword rules, strict | dev | 30 | 4.47 [3.87, 5.10] | −4.47 | 0% | 3% | |
| Keyword + most common | dev | 30 | 1.50 [1.00, 2.00] | +1.50 | 27% | 60% | |
| AI zero-shot (Gemini 3.8 Flash) | dev | 26 | 5.15 [4.42, 5.88] | −5.15 | 4% | 4% | 48% (κ 0.16) |
| ↳ same 26: guess 6 / most common / keyword | dev | 26 | 1.12 / 1.12 / 4.77 | | | | |
| ↳ AI − guess 6 / AI − keyword (paired) | dev | 26 | +4.04 [3.35, 4.69] / +0.38 [0.00, 0.73] | | | | |
| ↳ AI, abstract available / title only | dev | 16 / 10 | 4.12 [3.31, 4.88] / 6.80 | | | | κ 0.27 (abstract) |
| TIDieR, rater vs rater, first 10 trials | dev | 10 | total ICC 0.90 | | 66% items | | weighted κ 0.58 |
| TIDieR, rater vs rater, all independent | mixed | 40 | total ICC 0.76 | | 71% items | | weighted κ 0.58 |

Settings: AI prompt = 11 PEDro criteria + "answer 1 only if clearly satisfied"; temperature 0; max output 2,000 tokens;
JSON with decision + quote per item; up to 3 attempts per trial. 26 successful AI calls on the free Gemini tier
(20 requests/day limit and repeated 503 errors). AI vs PEDro total-score ICC 0.01; Yes-precision 98% (44/45),
Yes-recall 25% (44/179). Compute: CPU only, < 1 minute for all non-AI systems. Cost: $0.
</details>

### Extra checks
- **Without the abstract:** AI MAE 6.8 (title only) vs 4.1 (title + abstract) vs 1.1 (guess "6"). The abstract helps, but it is not enough.
- **Compared with humans:** two human experts agree at κ 0.36–0.80 on single PEDro items (Maher et al. 2003). The AI vs experts: κ 0.16.

### Error analysis: why the AI is wrong
All 156 AI mistakes on dev were categorised ([`results/error_analysis_LLM_dev26_all156.csv`](results/error_analysis_LLM_dev26_all156.csv)):

| Category | n | Example |
|---|---|---|
| No abstract at all | 77 | The AI only saw the title, so it said "No" to almost everything. |
| Not written in the abstract | 67 | The abstract says "randomized", but not that allocation was concealed. |
| Other | 12 | Unclear wording such as "single-blind", and one wrong abstract in PEDro (T060). |

**155 of 156 mistakes are a "No" where experts said "Yes".** The AI does not make things up. The keyword search did:
it said "Yes" to blinding too easily.

## Second task: TIDieR (how clearly do trials describe the treatment?)

Our two physiotherapists independently rated 40 trials on the 12 TIDieR items, from the full paper
([`annotation/`](annotation/)). Results are made by [`src/tidier_analysis.py`](src/tidier_analysis.py):

```bash
python3 src/tidier_analysis.py   # standard library only, reads annotation/TIDieR_40trials_independent_merged.xlsx
```

Scoring: Complete = 2, Partial = 1, Unclear = 1, Not reported = 0 (total 0–24 per trial). ICC(2,1) on the total
score, linear-weighted Cohen's κ on items, 5,000 trial-level bootstrap resamples (seed 2026) for 95% CIs.

| Subset | Trials | Total-score ICC [95% CI] | Weighted κ [95% CI] | Exact item agreement | Mean completeness |
|---|---|---|---|---|---|
| **All independent ratings** | **40** | **0.76** [0.59, 0.86] | **0.58** [0.52, 0.63] | **71.0%** (341/480) | **72.5%** [69.9, 75.0] |
| Batch 1 (calibration) | 10 | 0.61 [−0.13, 0.89] | 0.59 [0.51, 0.66] | 72.5% | 73.8% |
| Batch 2 | 17 | 0.90 [0.77, 0.95] | 0.57 [0.46, 0.66] | 68.6% | 71.8% |
| Batch 3 (new, Dec 2026) | 13 | 0.63 [0.19, 0.83] | 0.59 [0.51, 0.67] | 73.1% | 72.6% |

<details>
<summary>Per-item results (40 trials)</summary>

| # | TIDieR item | Not reported (rater 1 / rater 2) | Completeness | Exact agreement | Weighted κ |
|---|---|---|---|---|---|
| 1 | Brief name | 0 / 0 | 100.0% | 100.0% | – (no variation) |
| 2 | Why | 0 / 0 | 94.4% | 77.5% | 0.00 |
| 3 | What: materials | 0 / 1 | 65.6% | 65.0% | 0.20 |
| 4 | What: procedures | 0 / 0 | 66.2% | 60.0% | 0.13 |
| 5 | Who provided | 2 / 3 | 56.2% | 65.0% | 0.30 |
| 6 | How | 0 / 0 | 93.1% | 72.5% | 0.00 |
| 7 | Where | 0 / 0 | 91.9% | 72.5% | 0.08 |
| 8 | When and how much | 0 / 0 | 71.9% | 65.0% | 0.35 |
| 9 | Tailoring | 3 / 2 | 69.0% | 70.0% | 0.58 |
| 10 | Modifications | 34 / 21 | 21.2% | 65.0% | 0.49 |
| 11 | How well: planned | 3 / 5 | 76.9% | 67.5% | 0.51 |
| 12 | How well: actual | 7 / 6 | 63.8% | 72.5% | 0.67 |

Item-level κ is low where almost every trial gets the same label (items 2, 6, 7): with so little variation, κ
penalises even a few disagreements, although raw agreement is 72–78%.
</details>

- Agreement between the two raters on the total score is **good** (ICC 0.76, Koo & Li 2016).
- On average, about **72%** of the treatment description is complete.
- **Modifications** is the weakest item: 34 of 40 trials (rater 1) never say whether the treatment was changed
  during the study. "Who provided" (56%) and "How well: actual" (64%) are also often incomplete.
- The raters mostly disagree only between "complete" and "partial". The 139 disagreements go to consensus.
- T167 was rated by only one rater and is left out.

Output files: `results/tidier_summary.csv`, `results/tidier_item_metrics.csv`, `results/tidier_trial_scores.csv`,
`results/tidier_labels_long.csv`.

### TIDieR with an AI model (Gemini 3.6 Flash, abstract only)

[`src/llm_tidier.py`](src/llm_tidier.py) asks Gemini to label the 12 TIDieR items (Complete / Partial / Not
reported, with a quote) for the 40 rated trials. [`src/evaluate_tidier_llm.py`](src/evaluate_tidier_llm.py)
compares its labels with both raters.

```bash
export GEMINI_API_KEY=...
python3 src/llm_tidier.py --model gemini-3.6-flash
python3 src/evaluate_tidier_llm.py --model gemini-3.6-flash
```

No full-text PDFs were available, so the model read title + abstract only. 26 of the 40 trials have an abstract in
the PEDro export. **20 of these 26 were rated**; the other 6 (T159, T168, T187, T190, T250, T256) hit the free-tier
limit of 20 requests per day. Gemini 3.8 Flash (used for PEDro) had no quota left, so Gemini 3.6 Flash was used.

| Comparison (20 trials, 240 items) | Exact agreement | Weighted κ |
|---|---|---|
| Gemini vs rater 1 | 38.8% | 0.22 |
| Gemini vs rater 2 | 36.2% | 0.18 |
| Rater 1 vs rater 2 (same trials) | 70.0% | 0.55 |

- Mean completeness: **Gemini 35.8%** vs raters 73.1% / 72.3%.
- Gemini said "Not reported" for 105 of 240 items; the raters did so for 22 and 17.
- Same pattern as PEDro: the abstract does not contain the details (who provided, tailoring, adherence), so the
  model marks them as missing. Low completeness here means "not in the abstract", not "badly reported trial".

Output files: `results/predictions_TIDIER_gemini-3.6-flash.csv`, `results/tidier_llm_vs_raters_gemini-3.6-flash.csv`.

## Run 2 (Dec 2026): paid API, test set and full texts

Same model (Gemini 3.8 Flash), same zero-shot prompts, temperature 0. This run fills the gaps of the first run: the
PEDro test set, and full-text PDFs for the 40 trials rated by our physiotherapists. The sections above describe the first
run and are unchanged. The 26 dev trials of the first run are reused, not re-run.

**Hypothesis 1, PEDro: can the AI give the PEDro score?** (MAE in points, 95% CI)

| Trials | AI, abstract | AI, full text | Guess "6" | Keyword rules |
|---|---|---|---|---|
| Test, all (209; 95 have no abstract) | 4.48 [4.23, 4.75] | – | **1.07** [0.95, 1.19] | 4.22 [4.01, 4.43] |
| Test, abstract available (114) | 3.39 [3.12, 3.68] | – | **1.07** [0.91, 1.24] | 3.51 [3.25, 3.76] |
| Dev (30) | 4.97 [4.27, 5.63] | – | **1.23** [0.97, 1.53] | 4.47 [3.90, 5.07] |
| Pilot (20) | 4.05 [3.25, 4.85] | – | **1.05** [0.70, 1.40] | 3.85 [3.10, 4.55] |
| Full-text trials (40: 27 dev, 13 pilot) | 4.60 [4.03, 5.18] | **0.83** [0.60, 1.08] | 1.13 [0.88, 1.38] | 4.28 [3.75, 4.80] |
| ↳ abstract available (26) | 3.81 [3.15, 4.42] | **0.92** [0.62, 1.27] | 1.08 [0.77, 1.39] | 3.77 [3.19, 4.35] |

- From the abstract, the AI fails on the test set too: 3.41 points worse than guessing "6" (paired CI 3.12 to 3.72).
- With the full text, on the same 40 trials, the error drops by 3.78 points (CI 3.05 to 4.48); on the 26 trials that have
  an abstract, by 2.88 (CI 2.04 to 3.69). Items 2–11: agreement 53% → 90%, κ 0.20 → 0.78. Total-score ICC 0.04 → 0.70.
  Within ±1 point: 90%.
- Full text vs guessing "6": 0.30 points better, but the CI includes 0 (−0.65 to 0.05) and the gain is below our 0.5-point
  threshold, so this is **not** a proven advantage in MAE. Weakest full-text item: item 9, intention to treat (κ 0.22).

*In one sentence:* the AI cannot score PEDro from abstracts, but with the full paper it comes close to the experts.

**Hypothesis 2, TIDieR: does the AI agree with our two physiotherapists?** (40 trials, full text)

| Pair | Exact agreement | Weighted κ | Total-score ICC(2,1) |
|---|---|---|---|
| AI – Tansu | 78.3% [74.3, 82.2] | 0.66 [0.59, 0.72] | 0.51 [0.29, 0.69] |
| AI – Güzin | 66.5% [62.1, 70.6] | 0.46 [0.39, 0.53] | 0.40 [0.16, 0.60] |
| Tansu – Güzin | 72.4% [68.8, 75.8] | 0.58 [0.52, 0.63] | 0.76 [0.59, 0.86] |

- Here "Unclear" counts as "Partial" (the AI has no "Unclear" label), so Tansu – Güzin is 72.4%, not 71.0% as above.
- Items: the AI agrees with the raters about as well as they agree with each other (mean κ difference −0.02, CI −0.08 to 0.04).
- Total scores: agreement is clearly lower (ICC difference −0.30, CI −0.50 to −0.12). The AI is more generous: 19.2 of 24
  points on average, raters 17.5 and 17.3. It scores higher on 8 of 12 items, most on "When and how much" and "Tailoring",
  and lower on "Modifications".
- Where both raters gave the same label, the AI gave it too in 81.3% of cases [76.8, 85.6]. Where they differed, it sided
  with Tansu in 70% and with Güzin in 27%.
- Adding the AI as a third rater does not clearly change agreement: Fleiss' κ 0.51 → 0.49 (change −0.02, CI −0.07 to 0.03).
- The Consensus sheet holds only labels on which both raters already agreed, so it adds no separate comparison yet.

*In one sentence:* item by item the AI behaves like a third rater, but it gives higher total scores.

**Model comparison: is a larger model better?** Gemini 4 Carbon got the same prompts and the same inputs.

| Measure | Gemini 3.8 Flash | Gemini 4 Carbon | Tansu – Güzin |
|---|---|---|---|
| PEDro MAE, full text (40) | 0.83 [0.60, 1.08] | 0.70 [0.45, 0.98] | – |
| PEDro exact / within 1 point, full text | 32.5% / 90.0% | 50.0% / 85.0% | – |
| PEDro item κ, full text | 0.78 | 0.77 | – |
| PEDro total-score ICC, full text | 0.70 | 0.69 | – |
| PEDro MAE, abstract (229 rated by both) | 4.77 [4.53, 5.01] | 4.55 [4.34, 4.74] | – |
| PEDro MAE, abstract (all 259) | 4.50 | 4.27* | – |
| TIDieR agreement / κ / ICC with Tansu | 78.3% / 0.66 / 0.51 | 76.8% / 0.66 / 0.67 | 72.4% / 0.58 / 0.76 |
| TIDieR agreement / κ / ICC with Güzin | 66.5% / 0.46 / 0.40 | 66.5% / 0.49 / 0.60 | 72.4% / 0.58 / 0.76 |
| TIDieR match where both raters agree | 81.3% | 80.4% | – |
| TIDieR mean total (0–24) | 19.15 | 17.13 | 17.45 / 17.33 |

\* 229 trials rated, 30 projected (Flash's result on all trials plus the paired difference on the common trials).

- With full texts there is no proven difference: PEDro MAE -0.13 [-0.28, 0.03], mean TIDieR κ with the raters
  0.01 [-0.04, 0.07] (Carbon minus Flash).
- Carbon is less generous on TIDieR: its mean total and its total-score ICC are closer to the raters'.
- From abstracts both models fail. Carbon's small gain there comes only from trials without an abstract.

*In one sentence:* full text matters far more than a larger model.

![PEDro error: abstract vs full text](results/figures/1_pedro_error.png)
![PEDro error by model](results/figures/5_models_pedro.png)
![TIDieR agreement by model](results/figures/6_models_tidier.png)

All tables: [`results/final_summary.md`](results/final_summary.md). Turkish summary for the team:
[`results/takim_ozeti.md`](results/takim_ozeti.md).

**Limits:** the 40 full-text trials are dev and pilot trials, not test trials. One run per trial and model. The AI may have
seen some papers during its training. All 435 AI quotes were searched in the PDFs: 383 were found word for word; the other
52 are marked in the workbook and need a manual check. Apart from the demo page, the quotes are kept out of this repository (copyright).

```bash
pip install -r requirements.txt    # key in .env as GEMINI_API_KEY=... (ignored by git); PDFs in pdfs/<TRIAL_ID>.pdf
python src/run2.py --task tidier_fulltext --dry-run        # lists pending calls, sends nothing
python src/run2.py --task tidier_fulltext
python src/run2.py --task pedro_fulltext
python src/run2.py --task pedro_abstract --split test      # also: dev, pilot
python src/evaluate_run2.py --part pedro
python src/evaluate_run2.py --part tidier
python src/export_llm_sheet.py     # adds the sheet Rater_LLM to the annotation workbook
python src/run2.py --task pedro_fulltext --model gemini-4-carbon --budget 20   # second model, own files
for p in pedro tidier quotes models_pedro models_tidier; do python src/final_tables.py --part $p; done
python src/build_charts.py && python src/build_reports.py   # workbook, charts, summaries
```

`run2.py` resumes where it stopped and stops at a quota error or at the budget limit (`--budget`, default $10).
Outputs are in `results/run2/`. The raw answers (`raw_*.jsonl`) and the PDFs stay local because of copyright.

## Conclusion (first run)

- **Answer:** No. From the abstract alone, the AI cannot give PEDro scores. It needs the full paper.
- **What we learned:** the AI does not invent evidence. It misses evidence that the abstract does not contain.
- **Limitations:** no test-set AI run (API limit), only 26 dev trials, abstract only, one AI model.
- **Next:** give the AI the full papers of our 40 expert-rated trials, for PEDro and TIDieR.

## Reproduce

The raw PEDro export is not committed (copyright, PEDro terms of use). Place
`data/raw/PEDro_11112026.ris` (SHA-256 `195e6f66…`) to reproduce.

**Main results table, non-AI rows (one command, Python ≥ 3.9, standard library only):**
```bash
./run_all.sh   # rebuilds data, frozen split, all baselines and results/results_test_all.csv
```

**AI rows:**
```bash
pip install google-genai           # see requirements.txt (anthropic / openai providers are optional)
export GEMINI_API_KEY=...          # never commit keys
python3 src/llm_baseline.py --provider gemini --model gemini-3.8-flash --split dev
python3 src/evaluate.py --split dev
```
Re-running skips trials already done, so it can resume after API errors.

Seeds: split 2026 · bootstrap 2026 · AI temperature 0. Versions: Python 3.12, google-genai ≥ 1.0.

## Repository layout

| Path | Contents |
|---|---|
| `src/prepare_data.py` | parse RIS, eligibility, frozen pilot/dev/test split |
| `src/baselines.py` | B0 most common per item, B1 keyword strict, B2 keyword + most common, B3 constant median |
| `src/llm_baseline.py` | zero-shot LLM: title + abstract → 11 items + quotes (JSON) |
| `src/evaluate.py` | MAE, bias, exact, ±1, item accuracy/F1/κ, 5,000 trial-level bootstrap 95% CI |
| `src/llm_tidier.py` | zero-shot LLM: 12 TIDieR labels + quotes per trial (full-text PDF if present, else abstract) |
| `src/evaluate_tidier_llm.py` | LLM TIDieR labels vs both raters: agreement, weighted κ, completeness |
| `src/tidier_analysis.py` | TIDieR inter-rater reliability (ICC, weighted κ, agreement) and completeness per item / trial |
| `src/run2.py` | run 2: PEDro (abstract, full text) and TIDieR (full text) with any listed Gemini model; resumes, budget limit |
| `src/evaluate_run2.py`, `src/final_tables.py` | run 2 metrics, paired comparisons, model comparison, quote check |
| `src/export_llm_sheet.py` | adds the sheet Rater_LLM to the TIDieR workbook |
| `src/build_charts.py`, `src/build_reports.py` | charts, Excel workbook, English and Turkish summaries |
| `results/run2/`, `results/figures/` | run 2 predictions and tables (model name in the file name), charts |
| `results/` | all PEDro prediction and result tables, two error analysis files, TIDieR results (`tidier_*.csv`) |
| `data/` | split file and the test-split hash |
| `annotation/` | TIDieR form and the merged ratings of both raters |
| `demo/`, `src/build_demo.py` | offline demo with recorded AI answers, and the script that builds it |
| `slides/` | mid-project and final presentations (+ build scripts) |

## Changes since the mid-project

- **Model:** fixed to Gemini 3.8 Flash (Gemini 2.5 Flash is no longer available to new users). The two-step
  "quote, then decide" method, the full-text runs and the Claude Sonnet 5.5 comparison were not done because of the
  free API limit (20 requests/day).
- **Data:** same frozen split. AI ran on 26 of 30 dev trials. One PEDro record (T060) has another trial's abstract;
  it was kept and reported as an error category.
- **TIDieR:** 20 more trials added (pilot split), 40 in total rated by both physiotherapists. Rater 2's first attempt
  at the new trials was in a file that also showed rater 1's labels, so it was repeated blind; only blind ratings are reported.

## Contributions

- **Tansu Birinci Olgun** (research lead): research question and clinical framing, PEDro/TIDieR criteria, related work,
  TIDieR rater (40 trials), ablation and published-comparison section.
- **Güzin Kaya Aytutuldu:** clinical review, TIDieR rater, full-text retrieval, interpretation of results.
- **Derya Uysal:** data pipeline, frozen split, baselines, AI runs, evaluation and bootstrap, error analysis, slides.

**AI tools:** Claude (Anthropic): code drafting, analysis scripts, error categorisation support, slides and text editing.
ChatGPT/Codex: proposal drafting. Gemini 3.8 Flash: the system under test. All outputs were checked by the team.

## References

1. Huang J, et al. LLM-assisted risk-of-bias assessment in randomized controlled trials using RoB 2. *J Med Internet Res.* 2025;27:e70450. doi:10.2196/70450
2. Lai H, Ge L, Sun M, et al. Assessing the risk of bias in randomized clinical trials with large language models. *JAMA Netw Open.* 2024;7(5):e2412687. doi:10.1001/jamanetworkopen.2024.12687
3. Vidor et al. Assessing the risk of bias of clinical trials with LLMs and ROBUST-RCT. *Sci Rep.* 2026;16:13723. doi:10.1038/s41598-026-44303-z
4. Maher CG, Sherrington C, Herbert RD, Moseley AM, Elkins M. Reliability of the PEDro scale for rating quality of randomized controlled trials. *Phys Ther.* 2003;83(8):713–721. doi:10.1093/ptj/83.8.713
5. de Morton NA. The PEDro scale is a valid measure of the methodological quality of clinical trials: a demographic study. *Aust J Physiother.* 2009;55(2):129–133.
6. Hoffmann TC, Glasziou PP, Boutron I, et al. Better reporting of interventions: template for intervention description and replication (TIDieR) checklist and guide. *BMJ.* 2014;348:g1687.
7. Koo TK, Li MY. A guideline of selecting and reporting intraclass correlation coefficients for reliability research. *J Chiropr Med.* 2016;15(2):155–163.
8. Shi W, Zhang Y, Bian Y, et al. The physical and psychological effects of telerehabilitation-based exercise for patients with nonspecific low back pain: prospective randomized controlled trial. *JMIR mHealth uHealth.* 2024;12:e56580.

Data: Physiotherapy Evidence Database (PEDro), Advanced Search export, 11 Nov 2026, used under PEDro terms of use.
