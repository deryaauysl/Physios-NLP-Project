"""Compare LLM TIDieR labels (src/llm_tidier.py) with the two physiotherapists' independent ratings.

Usage:
  python3 src/tidier_analysis.py                     # makes results/tidier_labels_long.csv
  python3 src/evaluate_tidier_llm.py --model gemini-3.6-flash
Writes results/tidier_llm_vs_raters_<model>.csv (overall + per item). Same scoring as tidier_analysis.py:
Complete = 2, Partial = 1, Unclear = 1, Not reported = 0; linear-weighted Cohen's kappa.
"""
import argparse, csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tidier_analysis import POINTS, weighted_kappa, fmt  # noqa: E402


def compare(pairs):
    pairs = [(x, y) for x, y in pairs if x in POINTS and y in POINTS]
    a, b = [POINTS[x] for x, _ in pairs], [POINTS[y] for _, y in pairs]
    exact = 100 * sum(x == y for x, y in pairs) / len(pairs) if pairs else float("nan")
    return len(pairs), exact, weighted_kappa(a, b)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", default="gemini-3.6-flash"); args = ap.parse_args()
    tag = re.sub(r"[^A-Za-z0-9.-]", "_", args.model)
    llm = {r["trial_id"]: r for r in csv.DictReader(open(ROOT / f"results/predictions_TIDIER_{tag}.csv"))}
    hum, names = {}, {}
    for r in csv.DictReader(open(ROOT / "results/tidier_labels_long.csv")):
        hum[(r["trial_id"], int(r["item_no"]))] = (r["rater1_label"], r["rater2_label"])
        names[int(r["item_no"])] = r["item"]
    trials = [t for t in llm if (t, 1) in hum]
    items = sorted(names)

    def comp(get):
        vals = [sum(POINTS.get(get(t, i), 0) for i in items) / 24 for t in trials]
        return 100 * sum(vals) / len(vals)

    rows = []
    for scope, its in [("all items", items)] + [(f"item {i}: {names[i]}", [i]) for i in items]:
        row = {"scope": scope}
        for label, f in [("llm_vs_rater1", lambda t, i: (llm[t][f"item{i}"], hum[(t, i)][0])),
                         ("llm_vs_rater2", lambda t, i: (llm[t][f"item{i}"], hum[(t, i)][1])),
                         ("rater1_vs_rater2", lambda t, i: hum[(t, i)])]:
            n, ex, k = compare([f(t, i) for t in trials for i in its])
            row[f"{label}_exact_pct"], row[f"{label}_wkappa"] = fmt(ex, 1), fmt(k)
        row["llm_not_reported"] = sum(llm[t][f"item{i}"] == "Not reported" for t in trials for i in its)
        row["rater1_not_reported"] = sum(hum[(t, i)][0] == "Not reported" for t in trials for i in its)
        row["rater2_not_reported"] = sum(hum[(t, i)][1] == "Not reported" for t in trials for i in its)
        rows.append(row)

    out = ROOT / f"results/tidier_llm_vs_raters_{tag}.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"trials compared: {len(trials)} ({args.model}, sources: "
          f"{sorted({llm[t]['source'] for t in trials})})")
    print(f"mean completeness: LLM {comp(lambda t, i: llm[t][f'item{i}']):.1f}%, "
          f"rater1 {comp(lambda t, i: hum[(t, i)][0]):.1f}%, rater2 {comp(lambda t, i: hum[(t, i)][1]):.1f}%")
    r = rows[0]
    for k in ("llm_vs_rater1", "llm_vs_rater2", "rater1_vs_rater2"):
        print(f"{k:17s} exact {r[k + '_exact_pct']}%  weighted kappa {r[k + '_wkappa']}")
    print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
