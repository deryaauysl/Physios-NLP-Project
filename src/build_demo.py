"""Build the offline classroom demo: demo/template.html + recorded AI answers -> demo/index.html.

Standard library only, no API call. The output holds abstracts and short quotes from the papers;
the rights stay with the publishers.
"""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R2 = ROOT / "results/run2"


def rows(p):
    return list(csv.DictReader(open(p, encoding="utf-8")))


def raw(*paths):
    """trial_id -> parsed answer; failed calls are skipped."""
    out = {}
    for p in paths:
        for line in open(p, encoding="utf-8") if p.exists() else []:
            j = json.loads(line); r = j.get("raw") or ""
            try: out[j["trial_id"]] = json.loads(r[r.index("{"):r.rindex("}") + 1])
            except ValueError: pass
    return out


def main():
    gold = {r["trial_id"]: r for r in rows(ROOT / "data/trials.csv")}
    pa = {r["trial_id"]: r for r in rows(R2 / "predictions_pedro_abstract.csv")}
    pf = {r["trial_id"]: r for r in rows(R2 / "predictions_pedro_fulltext.csv")}
    qa = raw(ROOT / "results/raw_LLM_gemini-3.8-flash.jsonl", R2 / "raw_pedro_abstract.jsonl")
    qf, qt = raw(R2 / "raw_pedro_fulltext.jsonl"), raw(R2 / "raw_tidier_fulltext.jsonl")
    pt = {r["trial_id"]: r for r in rows(R2 / "predictions_tidier_fulltext.csv")}
    why = {(r["trial_id"], int(r["item"])): r["reason"] for r in rows(R2 / "error_analysis_pedro_fulltext.csv")}
    human = {}
    for r in rows(ROOT / "results/tidier_labels_long.csv"):
        human.setdefault(r["trial_id"], {})[int(r["item_no"])] = r

    def quote(src, t, k):
        v = src.get(t, {}).get(f"item{k}")
        return (v.get("quote") or "") if isinstance(v, dict) else ""

    trials, mismatch, noquote = [], 0, []
    for t in sorted(pf):
        if t not in qa: noquote.append(t)
        for src, pred in ((qa, pa), (qf, pf)):  # shown answers must equal the evaluated ones
            for k in range(1, 12):
                v = src.get(t, {}).get(f"item{k}")
                if isinstance(v, dict) and int(v["decision"]) != int(pred[t][f"item{k}"]): mismatch += 1
        g = gold[t]
        trials.append({
            "id": t, "title": g["title"], "journal": g["journal"], "abstract": g["abstract"],
            "total": {"abs": int(pa[t]["pred_total"]), "full": int(pf[t]["pred_total"]), "gold": int(g["pedro_total"])},
            "pedro": [{"abs": int(pa[t][f"item{k}"]), "full": int(pf[t][f"item{k}"]), "gold": int(g[f"item{k}"]),
                       "qa": quote(qa, t, k), "qf": quote(qf, t, k), "why": why.get((t, k), "")} for k in range(1, 12)],
            "tidier": [{"item": human[t][k]["item"], "ai": pt[t][f"item{k}"], "r1": human[t][k]["rater1_label"],
                        "r2": human[t][k]["rater2_label"], "q": quote(qt, t, k)} for k in range(1, 13)]})
    assert mismatch == 0, f"{mismatch} shown answers differ from the evaluated predictions"
    data = json.dumps(trials, ensure_ascii=False).replace("</", "<\\/")
    html = (ROOT / "demo/template.html").read_text(encoding="utf-8")
    assert html.count("/*DATA*/[]") == 1
    (ROOT / "demo/index.html").write_text(html.replace("/*DATA*/[]", data), encoding="utf-8")
    print(f"wrote demo/index.html: {len(trials)} trials; no recorded abstract quotes for {noquote or 'none'}")


if __name__ == "__main__":
    main()
