# Team 21 (Physios): Can an LLM reproduce confirmed PEDro scores for telerehabilitation RCTs?

CSE 484/654 NLP, Fall 2026. Tansu Birinci Olgun (research lead), Güzin Kaya Aytutuldu, Derya Uysal.

## Reproduce the baseline table (one command)
```
./run_all.sh
```
Needs Python >= 3.9, no extra packages. Input: `data/raw/PEDro_11112026.ris`, the PEDro Advanced Search export
("telerehabilitation" in Abstract & Title, method = clinical trial, exported 11 Nov 2026). The raw export and
abstracts are **not** redistributed in this repository (publisher copyright, PEDro terms of use); place the file
there to reproduce. Split is frozen with seed 2026; `data/split_manifest.json` holds the SHA-256 of the test IDs.

## LLM baseline
```
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...        # never commit keys
python3 src/llm_baseline.py --provider anthropic --model claude-sonnet-5-5 --split dev
python3 src/llm_baseline.py --provider anthropic --model claude-sonnet-5-5 --split test
python3 src/evaluate.py --split test --subset all
```

## Files
| file | what it does |
|---|---|
| src/prepare_data.py | parse RIS, eligibility, frozen pilot/dev/test split |
| src/baselines.py | B0 majority, B1 keyword-strict, B2 keyword+prior, B3 constant median |
| src/llm_baseline.py | zero-shot LLM, title+abstract -> 11 items + quotes (JSON) |
| src/evaluate.py | MAE, bias, exact, ±1, item accuracy/F1/kappa, 5,000 trial-level bootstrap 95% CI |
| results/ | tables, predictions, error analysis sample (40 errors, manually categorised) |

Seeds: split 2026, bootstrap 2026. LLM decoding: temperature 0.
AI tools: Claude (Anthropic) assisted code drafting and slide preparation; ChatGPT/Codex assisted proposal drafting.
