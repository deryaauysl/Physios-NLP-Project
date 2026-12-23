"""Zero-shot LLM baseline: one call per trial, title + abstract -> 11 PEDro item decisions (JSON).

Usage:
  export GEMINI_API_KEY=...  (or ANTHROPIC_API_KEY=... or OPENAI_API_KEY=...)
  python src/llm_baseline.py --provider gemini --model <gemini flash model name> --split dev
  python src/llm_baseline.py --provider anthropic --model claude-sonnet-4-5 --split dev
  python src/llm_baseline.py --provider openai --model gpt-4o-mini --split test
Writes results/predictions_LLM_<model>.csv (same format as the other baselines; evaluate.py picks it up)
and results/raw_LLM_<model>.jsonl (raw responses, for the quotation audit).
Temperature 0. Re-running skips trials already in the raw file, so it can resume after errors.
"""
import argparse, csv, json, os, re, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CRITERIA = """Rate this randomized trial report on 11 criteria (PEDro scale). Answer 1 (Yes) only if the text clearly
satisfies the criterion; if the information is missing or unclear, answer 0. Do not use outside knowledge.
item1  Eligibility criteria were specified.
item2  Subjects were randomly allocated to groups.
item3  Allocation was concealed.
item4  Groups were similar at baseline regarding the most important prognostic indicators.
item5  There was blinding of all subjects.
item6  There was blinding of all therapists who administered the therapy.
item7  There was blinding of all assessors who measured at least one key outcome.
item8  Measures of at least one key outcome were obtained from more than 85% of subjects initially allocated.
item9  All subjects with outcome measures received treatment or control as allocated, or key outcomes were analysed by intention to treat.
item10 Between-group statistical comparisons are reported for at least one key outcome.
item11 The study provides both point measures and measures of variability for at least one key outcome.
Return only JSON: {"item1": {"decision": 0 or 1, "quote": "short verbatim quote or empty"}, ..., "item11": {...}}"""


def call(provider, model, text):
    if provider == "anthropic":
        import anthropic
        r = anthropic.Anthropic().messages.create(model=model, max_tokens=2000, temperature=0,
            messages=[{"role": "user", "content": CRITERIA + "\n\nTRIAL REPORT:\n" + text}])
        return r.content[0].text
    if provider == "gemini":
        from google import genai  # pip install google-genai ; export GEMINI_API_KEY=...
        r = (globals().get("_GC") or globals().setdefault("_GC", genai.Client())).models.generate_content(model=model, contents=CRITERIA + "\n\nTRIAL REPORT:\n" + text,
            config={"temperature": 0, "response_mime_type": "application/json"})
        time.sleep(4)  # stay under free-tier requests-per-minute limits
        return r.text
    from openai import OpenAI
    r = OpenAI().chat.completions.create(model=model, temperature=0, response_format={"type": "json_object"},
        messages=[{"role": "user", "content": CRITERIA + "\n\nTRIAL REPORT:\n" + text}])
    return r.choices[0].message.content


def parse(raw):
    m = re.search(r"\{.*\}", raw, re.S)
    d = json.loads(m.group(0))
    return {f"item{k}": int(d[f"item{k}"]["decision"]) for k in range(1, 12)}, d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", choices=["anthropic", "openai", "gemini"], required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--split", default="dev", choices=["pilot", "dev", "test"])
    a = ap.parse_args()
    tag = re.sub(r"[^A-Za-z0-9.-]", "_", a.model)
    raw_path = ROOT / f"results/raw_LLM_{tag}.jsonl"
    done = {}
    if raw_path.exists():
        for line in open(raw_path):
            j = json.loads(line)
            if j["items"]: done[j["trial_id"]] = j  # failed trials are retried on the next run
    trials = [r for r in csv.DictReader(open(ROOT / "data/trials.csv", encoding="utf-8")) if r["split"] == a.split]
    with open(raw_path, "a") as f:
        for n, r in enumerate(trials):
            if r["trial_id"] in done:
                continue
            text = "TITLE: " + r["title"] + "\nABSTRACT: " + (r["abstract"] or "[no abstract available]")
            for attempt in range(3):
                try:
                    raw = call(a.provider, a.model, text); items, _ = parse(raw); break
                except Exception as e:  # one format/network retry policy: up to 3 attempts, then record failure
                    raw, items = f"ERROR: {e}", None; time.sleep(2)
            j = {"trial_id": r["trial_id"], "split": r["split"], "model": a.model, "raw": raw, "items": items}
            f.write(json.dumps(j) + "\n"); f.flush(); done[r["trial_id"]] = j
            print(f"{n+1}/{len(trials)} {r['trial_id']} {'ok' if items else 'FAILED'}")
    # write predictions for every split already run
    out = []
    for j in done.values():
        p = {"trial_id": j["trial_id"], "split": j["split"]}
        if j["items"]:
            p.update(j["items"]); p["pred_total"] = sum(j["items"][f"item{k}"] for k in range(2, 12))
        else:
            p.update({f"item{k}": "" for k in range(1, 12)}); p["pred_total"] = ""
        out.append(p)
    with open(ROOT / f"results/predictions_LLM_{tag}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    print("failures:", sum(1 for j in done.values() if not j["items"]))


if __name__ == "__main__":
    main()
