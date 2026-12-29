# Final summary: LLM ratings of PEDro and TIDieR

Reference model: Gemini 3.8 Flash. Zero-shot, one call per trial, temperature 0, JSON with a quote per item. The model never saw PEDro
scores. MAE is in points on the 0–10 PEDro scale; 95% CIs are bootstrap over trials (5,000 resamples, seed 2026). All tables with all
columns: `results/run2/*.csv`. Charts: `results/figures/`.

## Hypothesis 1: PEDro

From title and abstract alone, the model could not reproduce PEDro scores: over all 259 rated trials the mean absolute error was
4.50 [4.27, 4.73] points, and the model scored too low (bias -4.50). The error was 3.47 where an abstract was available
(n = 144) and 5.80 where only the title was available (n = 115). With the full text of 40 trials the error was
0.83 [0.60, 1.08], against 4.60 from the abstract of the same trials (difference -3.78 [-4.48, -3.05]). Item agreement
rose from 53.00% to 89.75% and kappa from 0.20 to 0.78;
90.00% of totals were within one point of PEDro.

**Title and abstract, all rated trials**

| Trials | n | MAE [95% CI] | Bias | Exact % | Within 1 pt % | Item agreement % | Item kappa | Total ICC |
|---|---|---|---|---|---|---|---|---|
| All 259 | 259 | 4.50 [4.27, 4.73] | -4.50 | 2.32 | 5.79 | 54.05 | 0.19 | 0.03 |
| Pilot | 20 | 4.05 [3.25, 4.85] | -4.05 | 5.00 | 10.00 | 58.50 | 0.23 | 0.01 |
| Dev | 30 | 4.97 [4.27, 5.63] | -4.97 | 3.33 | 3.33 | 49.67 | 0.17 | 0.04 |
| Test | 209 | 4.48 [4.22, 4.75] | -4.48 | 1.91 | 5.74 | 54.26 | 0.19 | 0.03 |
| Abstract available | 144 | 3.47 [3.22, 3.72] | -3.47 | 4.17 | 10.42 | 63.68 | 0.34 | 0.05 |
| No abstract (title only) | 115 | 5.80 [5.55, 6.07] | -5.80 | 0.00 | 0.00 | 42.00 | 0.00 | 0.00 |

**Same 40 trials, abstract vs full text**

| Input | n | MAE [95% CI] | Bias | Exact % | Within 1 pt % | Item agreement % | Item kappa | Total ICC |
|---|---|---|---|---|---|---|---|---|
| title + abstract | 40 | 4.60 [4.03, 5.18] | -4.60 | 5.00 | 5.00 | 53.00 | 0.20 | 0.04 |
| full text | 40 | 0.83 [0.60, 1.08] | 0.33 | 32.50 | 90.00 | 89.75 | 0.78 | 0.70 |
| difference (full text minus abstract) | 40 | -3.78 [-4.48, -3.05] | 4.93 | 27.50 | 85.00 | 36.75 | 0.58 | 0.66 |

**Agreement by item, full text (40 trials).** Kappa is "–" or 0 where almost all trials have the same answer.

| Item | PEDro yes % | LLM yes % | Agreement % | Kappa |
|---|---|---|---|---|
| 1. Eligibility criteria | 85.00 | 100.00 | 85.00 | 0.00 |
| 2. Random allocation | 100.00 | 97.50 | 97.50 | 0.00 |
| 3. Concealed allocation | 62.50 | 67.50 | 80.00 | 0.56 |
| 4. Baseline similarity | 87.50 | 95.00 | 87.50 | 0.23 |
| 5. Subject blinding | 0.00 | 0.00 | 100.00 | – |
| 6. Therapist blinding | 0.00 | 0.00 | 100.00 | – |
| 7. Assessor blinding | 65.00 | 62.50 | 92.50 | 0.84 |
| 8. Follow-up over 85% | 65.00 | 72.50 | 82.50 | 0.60 |
| 9. Intention to treat | 55.00 | 67.50 | 62.50 | 0.22 |
| 10. Between-group comparison | 100.00 | 100.00 | 100.00 | – |
| 11. Point measures and variability | 92.50 | 97.50 | 95.00 | 0.48 |

## Hypothesis 2: TIDieR

On 40 full-text trials the model agreed with the two physiotherapists on 78.29% (Tansu) and 66.46%
(Güzin) of the items; the two raters agreed with each other on 72.44%. Item agreement between model and raters was not
clearly different from agreement between raters (mean kappa difference -0.02 [-0.08, 0.04]), but agreement on total scores was lower
(ICC difference -0.30 [-0.50, -0.12]). The model was more generous: mean total 19.15 of 24, raters 17.45 and 17.33. It scored higher on
8 of 12 items and lower on 1 (Modifications). Where both raters gave the same label (347 items), the model gave it too in
81.27% [76.77, 85.59]. Where they differed (132 items), it matched Tansu in 70.45% and Güzin in
27.27%. Fleiss' kappa was 0.51 for the two raters and 0.49 with the model as third rater (change -0.02
[-0.07, 0.03]). "Unclear" counts as "Partial".

| Pair | Exact agreement % [95% CI] | Weighted kappa [95% CI] | Total-score ICC [95% CI] |
|---|---|---|---|
| LLM - Tansu | 78.29 [74.27, 82.18] | 0.66 [0.59, 0.72] | 0.51 [0.29, 0.69] |
| LLM - Güzin | 66.46 [62.08, 70.63] | 0.46 [0.39, 0.53] | 0.40 [0.16, 0.60] |
| Tansu - Güzin | 72.44 [68.75, 75.83] | 0.58 [0.52, 0.63] | 0.76 [0.59, 0.86] |

## Model comparison

Gemini 4 Carbon, a larger model, was not clearly better with full texts. Its PEDro error was 0.70 against 0.83 (paired difference
-0.13 [-0.28, 0.03]), and its mean TIDieR kappa with the raters was 0.58 against 0.56 (difference
0.01 [-0.04, 0.07]). Its mean TIDieR total (17.13) was closer to the raters' than Flash's (19.15). From abstracts both models
failed; Carbon's error was 0.23 points smaller on the 229 trials rated by both, and this came only from trials without an abstract.

**PEDro**

| Input | Trials | n | Model | MAE [95% CI] | Bias | Exact % | Within 1 pt % | Item agreement % | Item kappa | Total ICC | MAE difference to Flash [95% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| full text (PDF) | Full-text trials | 40 | gemini-3.8-flash | 0.83 [0.60, 1.08] | 0.33 | 32.50 | 90.00 | 89.75 | 0.78 | 0.70 | – |
| full text (PDF) | Full-text trials | 40 | gemini-4-carbon | 0.70 [0.45, 0.98] | 0.55 | 50.00 | 85.00 | 89.50 | 0.77 | 0.69 | -0.13 [-0.28, 0.03] |
| title + abstract | Trials rated by both models | 229 | gemini-3.8-flash | 4.77 [4.53, 5.01] | -4.77 | 0.87 | 3.06 | 51.48 | 0.17 | 0.02 | – |
| title + abstract | Trials rated by both models | 229 | gemini-4-carbon | 4.55 [4.34, 4.74] | -4.55 | 0.87 | 3.49 | 53.93 | 0.21 | 0.03 | -0.23 [-0.31, -0.14] |
| title + abstract | Of these, abstract available | 129 | gemini-3.8-flash | 3.72 [3.48, 3.97] | -3.72 | 1.55 | 5.43 | 61.40 | 0.31 | 0.04 | – |
| title + abstract | Of these, abstract available | 129 | gemini-4-carbon | 3.85 [3.61, 4.10] | -3.85 | 1.55 | 6.20 | 60.54 | 0.30 | 0.03 | 0.13 [0.05, 0.22] |
| title + abstract | Of these, title only | 100 | gemini-3.8-flash | 6.13 [5.91, 6.37] | -6.13 | 0.00 | 0.00 | 38.70 | 0.00 | 0.00 | – |
| title + abstract | Of these, title only | 100 | gemini-4-carbon | 5.44 [5.22, 5.67] | -5.44 | 0.00 | 0.00 | 45.40 | 0.09 | 0.01 | -0.69 [-0.78, -0.60] |
| title + abstract | Of these, test set | 183 | gemini-3.8-flash | 4.77 [4.51, 5.03] | -4.77 | 0.55 | 2.73 | 51.58 | 0.17 | 0.02 | – |
| title + abstract | Of these, test set | 183 | gemini-4-carbon | 4.56 [4.35, 4.78] | -4.56 | 0.55 | 3.28 | 53.83 | 0.21 | 0.03 | -0.20 [-0.30, -0.11] |
| title + abstract | All 259 trials | 259 | gemini-3.8-flash | 4.50 [4.27, 4.73] | -4.50 | – | – | – | – | – | – |
| title + abstract | All 259 trials* (*30 projected) | 229 | gemini-4-carbon | 4.27 [4.04, 4.50] | -4.27 | – | – | – | – | – | – |

\* 229 trials rated, 30 projected (Flash's result on all trials plus the paired difference on the common trials).

**TIDieR (40 trials, full text)**

| Rater | Agreement with Tansu % | Kappa | ICC | Agreement with Güzin % | Kappa | ICC | Match when raters agree % | Mean total (0–24) |
|---|---|---|---|---|---|---|---|---|
| gemini-3.8-flash | 78.29 | 0.66 | 0.51 | 66.46 | 0.46 | 0.40 | 81.27 | 19.15 |
| gemini-4-carbon | 76.83 | 0.66 | 0.67 | 66.46 | 0.49 | 0.60 | 80.40 | 17.13 |
| Tansu – Güzin | – | – | – | 72.44 | 0.58 | 0.76 | – | 17.45 / 17.33 |

**Failed calls**

| Model | Failed calls | Trials without a result |
|---|---|---|
| gemini-3.8-flash | 2 | 0 |
| gemini-4-carbon | 29 | 30 (abstract task) |

## Limits

The 40 full-text trials are dev and pilot trials, not test trials. One run per trial and model; the models may have seen some papers
in training. 52 of the TIDieR quotes were not found word for word in the PDFs; an automatic check puts 50 down to spacing, symbols or shortening and
could not find 2. They still need a manual check. 139 rater disagreements are not yet resolved, so there is no independent consensus label.
