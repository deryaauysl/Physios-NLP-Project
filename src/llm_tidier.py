"""Zero-shot LLM rating of the 12 TIDieR items for the 40 trials our two physiotherapists rated.

Input per trial: pdfs/<TRIAL_ID>.pdf if present (full text), otherwise title + abstract from data/trials.csv.
Trials with neither are skipped. One call per trial, temperature 0, JSON output.

Usage:
  export GEMINI_API_KEY=...
  python3 src/llm_tidier.py --model gemini-3.8-flash
Writes results/raw_TIDIER_<model>.jsonl and results/predictions_TIDIER_<model>.csv. Re-run to retry failed trials.
"""
import argparse, csv, json, re, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRIALS = ("T008 T015 T022 T028 T031 T033 T036 T042 T043 T044 T045 T047 T049 T050 T051 T056 T068 T073 T083 T087 "
          "T091 T100 T114 T122 T137 T139 T146 T149 T159 T168 T178 T187 T190 T202 T212 T214 T220 T250 T256 T257").split()
ITEMS = ["Brief name: a name or phrase that describes the intervention",
         "Why: rationale, theory or goal of the elements essential to the intervention",
         "What (materials): physical or informational materials used, and where they can be accessed",
         "What (procedures): the procedures, activities and processes used in the intervention",
         "Who provided: expertise, background and training of each type of provider",
         "How: modes of delivery (e.g. video call, app, phone) and whether individual or group",
         "Where: location(s) where the intervention occurred and necessary infrastructure",
         "When and how much: number of sessions, schedule, duration, intensity or dose",
         "Tailoring: whether and how the intervention was personalised, titrated or adapted",
         "Modifications: changes made to the intervention during the study (what, why, when, how)",
         "How well (planned): strategies planned to assess or maintain adherence or fidelity",
         "How well (actual): extent to which the intervention was delivered as planned"]
PROMPT = ("You rate how completely a randomized trial report describes its INTERVENTION, using the 12 TIDieR items.\n"
          "For each item answer exactly one label: \"Complete\" (enough detail to replicate), \"Partial\" (some but not all "
          "required detail), or \"Not reported\" (nothing on this item). Use only the text given.\n"
          + "\n".join(f"item{k+1}: {d}" for k, d in enumerate(ITEMS)) +
          "\nReturn only JSON: {\"item1\": {\"label\": \"Complete|Partial|Not reported\", \"quote\": \"short verbatim quote or empty\"}, ..., \"item12\": {...}}")
LABELS = {"complete": "Complete", "partial": "Partial", "not reported": "Not reported"}


def call(client, model, parts):
    from google.genai import types
    r = client.models.generate_content(model=model, contents=parts,
                                       config=types.GenerateContentConfig(temperature=0, response_mime_type="application/json"))
    time.sleep(4)
    return r.text


def parse(raw):
    d = json.loads(re.search(r"\{.*\}", raw, re.S).group(0))
    return {f"item{k}": LABELS[d[f"item{k}"]["label"].strip().lower()] for k in range(1, 13)}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", default="gemini-3.8-flash"); a = ap.parse_args()
    from google import genai
    from google.genai import types
    client = genai.Client()
    tag = re.sub(r"[^A-Za-z0-9.-]", "_", a.model)
    raw_path = ROOT / f"results/raw_TIDIER_{tag}.jsonl"
    done = {}
    if raw_path.exists():
        for line in open(raw_path):
            j = json.loads(line)
            if j["items"]: done[j["trial_id"]] = j
    trials = {r["trial_id"]: r for r in csv.DictReader(open(ROOT / "data/trials.csv", encoding="utf-8"))}
    pdf_dir = ROOT / "pdfs"
    order = sorted(TRIALS, key=lambda t: (not (pdf_dir / f"{t}.pdf").exists(), t))  # full texts first
    with open(raw_path, "a") as f:
        for n, t in enumerate(order):
            if t in done: continue
            pdf = pdf_dir / f"{t}.pdf"
            if pdf.exists():
                parts = [types.Part.from_bytes(data=pdf.read_bytes(), mime_type="application/pdf"), PROMPT]; src = "full_text"
            elif trials[t]["abstract"]:
                parts = [PROMPT + "\n\nTRIAL REPORT:\nTITLE: " + trials[t]["title"] + "\nABSTRACT: " + trials[t]["abstract"]]; src = "abstract"
            else:
                print(f"{n+1}/{len(order)} {t} skipped (no PDF, no abstract)"); continue
            items = None
            for attempt in range(3):
                try:
                    raw = call(client, a.model, parts); items = parse(raw); break
                except Exception as e:
                    raw = f"ERROR: {e}"; time.sleep(5)
            j = {"trial_id": t, "source": src, "model": a.model, "raw": raw, "items": items}
            f.write(json.dumps(j) + "\n"); f.flush()
            if items: done[t] = j
            print(f"{n+1}/{len(order)} {t} {src} {'ok' if items else 'FAILED'}")
    with open(ROOT / f"results/predictions_TIDIER_{tag}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["trial_id", "source"] + [f"item{k}" for k in range(1, 13)])
        for t in TRIALS:
            if t in done: w.writerow([t, done[t]["source"]] + [done[t]["items"][f"item{k}"] for k in range(1, 13)])
    print("rated:", len(done), "of", len(TRIALS))


if __name__ == "__main__":
    main()
