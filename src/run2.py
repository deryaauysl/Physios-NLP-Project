"""Run 2: Gemini (paid tier) on PEDro and TIDieR. Same prompts as llm_baseline.py / llm_tidier.py, one zero-shot call.

Usage (GEMINI_API_KEY from the environment or .env):
  .venv/bin/python src/run2.py --task pedro_abstract --split dev|test|pilot
  .venv/bin/python src/run2.py --task tidier_fulltext
  .venv/bin/python src/run2.py --task pedro_fulltext
Add --dry-run to list the pending calls without sending anything.
Writes results/run2/raw_<task>.jsonl (every attempt, with token use) and results/run2/predictions_<task>.csv.
Resumes where it stopped. Stops at once on quota/auth errors and when the total spend of all tasks nears --budget.
The 26 dev trials of the first run (results/raw_LLM_gemini-3.8-flash.jsonl) are read, never rewritten.
"""
import argparse, csv, datetime, json, os, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from llm_baseline import CRITERIA, parse as parse_pedro
from llm_tidier import PROMPT, TRIALS, parse as parse_tidier

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/run2"
REFERENCE = MODEL = "gemini-3.8-flash"
PRICES = {"gemini-4-carbon": (4.00, 20.00)}  # USD per 1M tokens (input, output incl. thinking), paid standard tier
TASKS = ("pedro_abstract", "tidier_fulltext", "pedro_fulltext")
RESERVE = 1.00  # USD kept free for calls in flight


def cost(u):
    """USD; paid standard tier. Output price includes thinking tokens. Prices double on 2027-01-01."""
    if MODEL != REFERENCE:
        pin, pout = PRICES[MODEL]
        return (u.get("in", 0) * pin + (u.get("out", 0) + u.get("think", 0)) * pout) / 1e6
    pin, pout = (0.75, 3.75) if datetime.date.today() < datetime.date(2027, 1, 1) else (1.50, 7.50)
    return (u.get("in", 0) * pin + (u.get("out", 0) + u.get("think", 0)) * pout) / 1e6


def name(kind, task):
    """The reference model keeps its original file names; every other model has its name in the file name."""
    return OUT / f"{kind}_{task}{'' if MODEL == REFERENCE else '__' + MODEL}.{'jsonl' if kind == 'raw' else 'csv'}"


def rows(path):
    return [json.loads(x) for x in open(path, encoding="utf-8")] if path.exists() else []


def spent():
    return sum(j.get("cost_usd", 0) for t in TASKS for j in rows(name("raw", t)))


def load_done(task):
    done = {}
    if task == "pedro_abstract" and MODEL == REFERENCE:
        for j in rows(ROOT / f"results/raw_LLM_{MODEL}.jsonl"):
            if j["items"]: done[j["trial_id"]] = {**j, "source": "abstract", "run": 1}
    for j in rows(name("raw", task)):
        if j["items"]: done[j["trial_id"]] = {**j, "run": 2}
    return done


def write_predictions(task, trials):
    done = load_done(task)
    with open(name("predictions", task), "w", newline="") as f:
        w = csv.writer(f)
        n = 13 if task.startswith("tidier") else 12
        w.writerow(["trial_id", "split", "source", "run"] + [f"item{k}" for k in range(1, n)]
                   + ([] if n == 13 else ["pred_total"]))
        for t in sorted(done):
            j, it = done[t], done[t]["items"]
            src = j["source"] if task != "pedro_abstract" or trials[t]["abstract"] else "title_only"
            vals = [it[f"item{k}"] for k in range(1, n)]
            w.writerow([t, trials[t]["split"], src, j["run"]] + vals + ([] if n == 13 else [sum(vals[1:])]))
    return len(done)


def main():
    global MODEL
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=TASKS, required=True)
    ap.add_argument("--split", choices=["pilot", "dev", "test", "all"])
    ap.add_argument("--model", default=REFERENCE, choices=[REFERENCE, *PRICES])
    ap.add_argument("--limit", type=int, help="send at most this many pending trials")
    ap.add_argument("--budget", type=float, default=10.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    MODEL = a.model
    if a.task == "pedro_abstract" and not a.split: ap.error("--split is required for pedro_abstract")
    OUT.mkdir(parents=True, exist_ok=True)
    trials = {r["trial_id"]: r for r in csv.DictReader(open(ROOT / "data/trials.csv", encoding="utf-8"))}
    ids = [t for t, r in trials.items() if r["split"] in ((a.split,) if a.split != "all" else ("pilot", "dev", "test"))] if a.task == "pedro_abstract" else list(TRIALS)
    done = load_done(a.task)
    todo = [t for t in ids if t not in done][:a.limit]
    print(f"{MODEL} {a.task} {a.split or ''}: {len(todo)} pending of {len(ids)}; spent so far ${spent():.3f} of ${a.budget:.2f}", flush=True)
    if a.dry_run:
        print(" ".join(todo)); return
    if (ROOT / ".env").exists():
        for line in open(ROOT / ".env"):
            if line.startswith("GEMINI_API_KEY="):
                os.environ.setdefault("GEMINI_API_KEY", line.split("=", 1)[1].strip().strip("\"'"))
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"], http_options=types.HttpOptions(timeout=300_000))
    parse = parse_tidier if a.task.startswith("tidier") else lambda raw: parse_pedro(raw)[0]
    stop, failed, lock, count = [], [], threading.Lock(), [0]

    def rate(t):
        r, pdf = trials[t], ROOT / f"pdfs/{t}.pdf"
        prompt = PROMPT if a.task.startswith("tidier") else CRITERIA
        text = "TITLE: " + r["title"] + "\nABSTRACT: " + (r["abstract"] or "[no abstract available]")
        if a.task != "pedro_abstract" and pdf.exists():
            parts, src = [types.Part.from_bytes(data=pdf.read_bytes(), mime_type="application/pdf"), prompt], "full_text"
        else:
            parts, src = prompt + "\n\nTRIAL REPORT:\n" + text, "abstract"
        items = None
        for attempt in range(3):
            with lock:  # spend is re-read from disk, so tasks running in parallel share one budget
                if not stop and spent() + RESERVE > a.budget: stop.append("budget limit reached")
                if stop: return
            u, raw, ver = {}, "", None
            try:
                resp = client.models.generate_content(model=MODEL, contents=parts, config=types.GenerateContentConfig(
                    temperature=0, response_mime_type="application/json"))
                m = resp.usage_metadata
                u = {"in": m.prompt_token_count or 0, "out": m.candidates_token_count or 0, "think": m.thoughts_token_count or 0}
                raw, ver = resp.text or "", resp.model_version
                items = parse(raw)
            except Exception as e:
                raw = raw or f"ERROR: {type(e).__name__}: {str(e)[:600]}"
                if getattr(e, "code", None) in (400, 401, 402, 403, 404, 429): stop.append(raw[:300])
            with lock, open(name("raw", a.task), "a", encoding="utf-8") as f:
                f.write(json.dumps({"trial_id": t, "split": r["split"], "source": src, "model": MODEL, "model_version": ver,
                                    "time": datetime.datetime.now().isoformat(timespec="seconds"), "usage": u,
                                    "cost_usd": cost(u), "raw": raw, "items": items}) + "\n")
            if items or stop: break
            time.sleep(10 * (attempt + 1))
        with lock:
            count[0] += 1
            if not items:
                failed.append(t)
                if len(failed) >= 5 and not stop: stop.append("5 failed trials")
            print(f"{count[0]}/{len(todo)} {t} {src} {'ok' if items else 'FAILED'} {u}", flush=True)

    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(rate, todo))
    if stop: print("STOPPED:", stop[0])
    total = spent()
    print("predictions:", write_predictions(a.task, trials), "| failed:", failed, f"| spent ${total:.3f}")


if __name__ == "__main__":
    main()
