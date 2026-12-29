"""Evaluate run 2 (src/run2.py). Standard library only. 5,000 trial-level bootstrap resamples, seed 2026.

Usage: python3 src/evaluate_run2.py --part pedro|tidier   (independent parts, can run in parallel)
pedro  -> results/run2/pedro_summary.csv, pedro_paired.csv, pedro_items.csv
tidier -> results/run2/tidier_pairs.csv, tidier_items.csv, tidier_consensus.csv
"""
import argparse, csv, random
from pathlib import Path
from evaluate import kappa
from tidier_analysis import POINTS, icc21

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/run2"
B, SEED = 5000, 2026


def read(p):
    return list(csv.DictReader(open(ROOT / p, encoding="utf-8")))


def write(name, data):
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0])); w.writeheader(); w.writerows(data)


def boot(units, stat):
    """95% percentile CIs of a dict-valued statistic."""
    rng, vals = random.Random(SEED), {}
    for _ in range(B):
        for k, v in stat(rng.choices(units, k=len(units))).items():
            if v == v: vals.setdefault(k, []).append(v)
    return {k: (sorted(v)[int(.025 * len(v))], sorted(v)[int(.975 * len(v)) - 1]) for k, v in vals.items()}


def with_ci(units, stat, d=3):
    point, ci = stat(units), boot(units, stat)
    row = {}
    for k, v in point.items():
        lo, hi = ci.get(k, (float("nan"),) * 2)
        row.update({k: round(v, d), k + "_lo": round(lo, d), k + "_hi": round(hi, d)})
    return row


def pedro():
    gold = {r["trial_id"]: r for r in read("data/trials.csv")}
    L = lambda p: {r["trial_id"]: r for r in read(p)}
    S = {"LLM abstract": L("results/run2/predictions_pedro_abstract.csv"), "LLM full text": L("results/run2/predictions_pedro_fulltext.csv"),
         "guess 6": L("results/predictions_B3_constant_median.csv"), "keyword": L("results/predictions_B1_keyword_strict.csv")}
    conf = [t for t, r in gold.items() if r["split"] in ("pilot", "dev", "test")]
    sets = {}
    for s in ("test", "dev", "pilot"):
        ids = [t for t in conf if gold[t]["split"] == s]
        sets[s] = ids; sets[s + ", abstract available"] = [t for t in ids if gold[t]["abstract"]]
    ft = sorted(S["LLM full text"])
    sets["full-text 40"] = ft; sets["full-text 40, abstract available"] = [t for t in ft if gold[t]["abstract"]]
    y = lambda t: int(gold[t]["pedro_total"])
    summ, pair, items = [], [], []
    for name, ids in sets.items():
        systems = [s for s in S if s != "LLM full text" or name.startswith("full-text")]
        for s in systems:
            u = [(y(t), int(S[s][t]["pred_total"])) for t in ids]
            def st(x):
                n, e = len(x), [p - g for g, p in x]
                return {"MAE": sum(map(abs, e)) / n, "bias": sum(e) / n, "exact": sum(v == 0 for v in e) / n,
                        "within1": sum(abs(v) <= 1 for v in e) / n, "ICC21": icc21([a for a, _ in x], [b for _, b in x])}
            summ.append({"set": name, "system": s, "n": len(u), **with_ci(u, st)})
            if S[s][ids[0]]["item2"] != "" and s != "guess 6":
                for k in range(1, 12):
                    g = [int(gold[t][f"item{k}"]) for t in ids]; p = [int(S[s][t][f"item{k}"]) for t in ids]
                    items.append({"set": name, "system": s, "item": k, "n": len(g), "gold_yes": round(sum(g) / len(g), 3),
                                  "pred_yes": round(sum(p) / len(p), 3), "agreement": round(sum(a == b for a, b in zip(g, p)) / len(g), 3),
                                  "kappa": round(kappa(g, p), 3)})
                g = [int(gold[t][f"item{k}"]) for t in ids for k in range(2, 12)]; p = [int(S[s][t][f"item{k}"]) for t in ids for k in range(2, 12)]
                items.append({"set": name, "system": s, "item": "2-11 pooled", "n": len(g), "gold_yes": round(sum(g) / len(g), 3),
                              "pred_yes": round(sum(p) / len(p), 3), "agreement": round(sum(a == b for a, b in zip(g, p)) / len(g), 3),
                              "kappa": round(kappa(g, p), 3)})
        cmp = [("LLM abstract", "guess 6"), ("LLM abstract", "keyword")]
        if name.startswith("full-text"): cmp += [("LLM full text", "LLM abstract"), ("LLM full text", "guess 6"), ("LLM full text", "keyword")]
        for a, b in cmp:
            d = [abs(int(S[a][t]["pred_total"]) - y(t)) - abs(int(S[b][t]["pred_total"]) - y(t)) for t in ids]
            pair.append({"set": name, "A": a, "B": b, "n": len(d), **with_ci(d, lambda x: {"MAE_A_minus_B": sum(x) / len(x)})})
    write("pedro_summary.csv", summ); write("pedro_paired.csv", pair); write("pedro_items.csv", items)


def tidier():
    llm = {r["trial_id"]: r for r in read("results/run2/predictions_tidier_fulltext.csv")}
    lab, names = {}, {}
    for r in read("results/tidier_labels_long.csv"):
        i = int(r["item_no"]); names[i] = r["item"]
        # points; None = "Not applicable". Unclear counts as Partial (1), as in tidier_analysis.py.
        lab.setdefault(r["trial_id"], {})[i] = (POINTS.get(llm[r["trial_id"]][f"item{i}"]), POINTS.get(r["rater1_label"]), POINTS.get(r["rater2_label"]))
    R = {"LLM": 0, "Tansu": 1, "Guzin": 2}
    P = [("LLM", "Tansu"), ("LLM", "Guzin"), ("Tansu", "Guzin")]
    units = [[lab[t][i] for i in sorted(names)] for t in sorted(lab)]

    def wk(c, n):  # linear-weighted kappa from a 3x3 count table
        a = [sum(c[i]) for i in range(3)]; b = [sum(c[i][j] for i in range(3)) for j in range(3)]
        w = [[1 - abs(i - j) / 2 for j in range(3)] for i in range(3)]
        po = sum(w[i][j] * c[i][j] for i in range(3) for j in range(3)) / n
        pe = sum(w[i][j] * a[i] * b[j] for i in range(3) for j in range(3)) / n ** 2
        return (po - pe) / (1 - pe) if pe < 1 else float("nan")

    def pair_stats(cells, x, y):
        c = [[0] * 3 for _ in range(3)]
        for v in cells:
            if v[x] is not None and v[y] is not None: c[v[x]][v[y]] += 1
        n = sum(map(sum, c))
        return n, sum(c[i][i] for i in range(3)) / n, wk(c, n)

    def fleiss(cells, who):
        P_, tot, n = 0, [0] * 3, 0
        k = len(who)
        for v in cells:
            r = [v[w] for w in who]
            if None in v: continue
            cnt = [r.count(j) for j in range(3)]; n += 1
            P_ += (sum(q * q for q in cnt) - k) / (k * (k - 1))
            for j in range(3): tot[j] += cnt[j]
        pe = sum((q / (n * k)) ** 2 for q in tot)
        return (P_ / n - pe) / (1 - pe) if pe < 1 else float("nan")

    def st(x):
        cells, o = [v for u in x for v in u], {}
        T = [[sum(v[w] or 0 for v in u) for u in x] for w in range(3)]
        for a, b in P:
            _, ex, k = pair_stats(cells, R[a], R[b]); o[f"{a}-{b}|exact"] = ex; o[f"{a}-{b}|wkappa"] = k
            o[f"{a}-{b}|ICC21_total"] = icc21(T[R[a]], T[R[b]])
        for m in ("exact", "wkappa", "ICC21_total"):
            o[f"mean LLM-human minus human-human|{m}"] = (o[f"LLM-Tansu|{m}"] + o[f"LLM-Guzin|{m}"]) / 2 - o[f"Tansu-Guzin|{m}"]
        same = [v for v in cells if None not in v and v[1] == v[2]]
        o["LLM vs shared human label|exact"] = sum(v[0] == v[1] for v in same) / len(same)
        o["LLM vs shared human label|wkappa"] = pair_stats(same, 0, 1)[2]
        diff = [v for v in cells if None not in v and v[1] != v[2]]
        o["humans disagree: LLM = Tansu|share"] = sum(v[0] == v[1] for v in diff) / len(diff)
        o["humans disagree: LLM = Guzin|share"] = sum(v[0] == v[2] for v in diff) / len(diff)
        f2, f3 = fleiss(cells, (1, 2)), fleiss(cells, (0, 1, 2))
        o["2 humans|fleiss"] = f2; o["2 humans + LLM|fleiss"] = f3; o["change when LLM added|fleiss"] = f3 - f2
        for n, w in R.items(): o[f"{n}|mean_total_0_24"] = sum(T[w]) / len(x)
        return o

    point, ci = st(units), boot(units, st)
    data = [{"comparison": k.split("|")[0], "metric": k.split("|")[1], "value": round(v, 6), "lo": round(ci[k][0], 6), "hi": round(ci[k][1], 6)}
            for k, v in point.items()]
    key = lambda r: r["metric"] in ("exact", "wkappa", "ICC21_total") and "shared" not in r["comparison"]
    write("tidier_pairs.csv", [r for r in data if key(r)]); write("tidier_consensus.csv", [r for r in data if not key(r)])
    out = []
    for n, i in enumerate(sorted(names)):
        cells = [u[n] for u in units]; row = {"item_no": i, "item": names[i]}
        for a, b in P:
            _, ex, k = pair_stats(cells, R[a], R[b]); row[f"{a}-{b}_exact"] = round(ex, 3); row[f"{a}-{b}_wkappa"] = round(k, 3)
        same = [v for v in cells if None not in v and v[1] == v[2]]
        row["n_humans_agree"] = len(same); row["LLM_matches_shared"] = round(sum(v[0] == v[1] for v in same) / len(same), 3)
        d = [v[0] - (v[1] + v[2]) / 2 for v in cells if None not in v]
        lo, hi = boot(d, lambda x: {"d": sum(x) / len(x)})["d"]
        row.update({"LLM_minus_human_mean_points": round(sum(d) / len(d), 6), "lo": round(lo, 6), "hi": round(hi, 6),
                    "direction": "LLM higher" if lo > 0 else "LLM lower" if hi < 0 else "no clear difference"})
        out.append(row)
    write("tidier_items.csv", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--part", choices=["pedro", "tidier"], required=True)
    {"pedro": pedro, "tidier": tidier}[ap.parse_args().part]()
