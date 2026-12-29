"""Evaluate prediction files against confirmed PEDro labels with a trial-level bootstrap.

Usage: python src/evaluate.py [--split test|dev] [--subset all|abstract]
Reads results/predictions_*.csv; writes results/results_<split>_<subset>.csv and results/item_metrics_<split>_<subset>.csv
"""
import argparse, csv, glob, random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ITEMS = [f"item{k}" for k in range(1, 12)]
B, SEED = 5000, 2026


def kappa(y, p):
    n = len(y); po = sum(a == b for a, b in zip(y, p)) / n
    py1, pp1 = sum(y) / n, sum(p) / n
    pe = py1 * pp1 + (1 - py1) * (1 - pp1)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def f1(y, p):
    tp = sum(a == 1 and b == 1 for a, b in zip(y, p)); fp = sum(a == 0 and b == 1 for a, b in zip(y, p))
    fn = sum(a == 1 and b == 0 for a, b in zip(y, p))
    return 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else float("nan")


def summary(pairs):
    err = [p - y for y, p in pairs]
    n = len(err)
    return {"MAE": sum(abs(e) for e in err) / n, "bias": sum(err) / n,
            "exact": sum(e == 0 for e in err) / n, "within1": sum(abs(e) <= 1 for e in err) / n}


def ci(vals):
    v = sorted(vals); return v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--split", default="test"); ap.add_argument("--subset", default="all")
    a = ap.parse_args()
    gold = {r["trial_id"]: r for r in csv.DictReader(open(ROOT / "data/trials.csv", encoding="utf-8"))}
    res, items_out = [], []
    for fp in sorted(glob.glob(str(ROOT / "results/predictions_*.csv"))):
        if "predictions_TIDIER_" in fp: continue  # TIDieR labels, not PEDro scores
        system = Path(fp).stem.replace("predictions_", "")
        preds = [p for p in csv.DictReader(open(fp)) if p["split"] == a.split]
        if a.subset == "abstract":
            preds = [p for p in preds if gold[p["trial_id"]]["abstract_available"] == "1"]
        n_expected = sum(1 for g in gold.values() if g["split"] == a.split and (a.subset == "all" or g["abstract_available"] == "1"))
        valid = [p for p in preds if p.get("pred_total", "") not in ("", None)]
        if not valid:
            continue
        pairs = [(int(gold[p["trial_id"]]["pedro_total"]), int(p["pred_total"])) for p in valid]
        point = summary(pairs)
        rng = random.Random(SEED); boots = {k: [] for k in point}
        for _ in range(B):
            s = summary([pairs[rng.randrange(len(pairs))] for _ in pairs])
            for k in s: boots[k].append(s[k])
        row = {"system": system, "split": a.split, "subset": a.subset, "n": len(pairs), "coverage": len(pairs) / n_expected}
        for k in point:
            lo, hi = ci(boots[k]); row[k] = round(point[k], 3); row[f"{k}_lo"] = round(lo, 3); row[f"{k}_hi"] = round(hi, 3)
        f1s = []
        has_items = valid[0]["item2"] != ""
        for i in (ITEMS if has_items else []):
            y = [int(gold[p["trial_id"]][i]) for p in valid]; pr = [int(p[i]) for p in valid]
            acc = sum(u == v for u, v in zip(y, pr)) / len(y); fi = f1(y, pr); ka = kappa(y, pr)
            items_out.append({"system": system, "item": i, "n": len(y), "prevalence_yes": round(sum(y) / len(y), 3),
                              "accuracy": round(acc, 3), "F1_yes": round(fi, 3), "kappa": round(ka, 3)})
            if i != "item1": f1s.append(acc)
        row["mean_item_acc_2_11"] = round(sum(f1s) / len(f1s), 3) if f1s else ""
        res.append(row)
    tag = f"{a.split}_{a.subset}"
    for name, data in [(f"results_{tag}", res), (f"item_metrics_{tag}", items_out)]:
        with open(ROOT / f"results/{name}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0].keys())); w.writeheader(); w.writerows(data)
    for r in res:
        print(f"{r['system']:22s} n={r['n']:3d} MAE={r['MAE']:.2f} [{r['MAE_lo']:.2f},{r['MAE_hi']:.2f}] "
              f"bias={r['bias']:+.2f} exact={r['exact']:.2f} ±1={r['within1']:.2f} itemacc={r['mean_item_acc_2_11']}")


if __name__ == "__main__":
    main()
