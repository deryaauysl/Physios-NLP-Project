"""TIDieR inter-rater analysis: two physiotherapists, 12 TIDieR items, full text.

Usage:
  python3 src/tidier_analysis.py [annotation/TIDieR_40trials_independent_merged.xlsx]

Reads the Rater_Tansu, Rater_Guzin and Trials sheets (Python standard library only, no openpyxl) and writes:
  results/tidier_labels_long.csv     one row per trial x item: both raters' labels and scores
  results/tidier_item_metrics.csv    per item: label counts, completeness, agreement, weighted kappa
  results/tidier_trial_scores.csv    per trial: total completeness score of each rater
  results/tidier_summary.csv         overall reliability (ICC, weighted kappa, agreement) for all / first-10 / batches

Scoring: Complete = 2, Partial = 1, Unclear = 1 (information present but ambiguous), Not reported = 0;
Not applicable is left out of the denominator. Completeness % = points / (2 x applicable items). Total score per trial = sum of item points (0-24).
Weighted kappa: Cohen's, linear weights over the ordinal scale Not reported < Partial/Unclear < Complete.
ICC: two-way random effects, absolute agreement, single rater, ICC(2,1) (Koo & Li 2016).
Bootstrap 95% CI: 5,000 trial-level resamples, seed 2026.
"""
import csv, random, re, sys, zipfile, xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
POINTS = {"Complete": 2, "Partial": 1, "Unclear": 1, "Not reported": 0}
LABELS = ["Complete", "Partial", "Not reported", "Unclear", "Not applicable"]
RATERS = {"Rater_Tansu": "rater1", "Rater_Guzin": "rater2"}
SEED, B = 2026, 5000


def read_xlsx(path):
    """Return {sheet name: list of rows (lists of cell strings)} using only the standard library."""
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            shared.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    sheets = {}
    for s in ET.fromstring(z.read("xl/workbook.xml")).find("m:sheets", NS):
        target = rels[s.get("{%s}id" % NS["r"])].lstrip("/")
        target = target if target.startswith("xl/") else "xl/" + target
        rows = []
        for row in ET.fromstring(z.read(target)).iter("{%s}row" % NS["m"]):
            cells = {}
            for c in row.findall("m:c", NS):
                col = re.match(r"[A-Z]+", c.get("r")).group()
                v, t = c.find("m:v", NS), c.get("t")
                if t == "s" and v is not None:
                    val = shared[int(v.text)]
                elif t == "inlineStr":
                    val = "".join(x.text or "" for x in c.iter("{%s}t" % NS["m"]))
                else:
                    val = v.text if v is not None else ""
                cells[col] = (val or "").strip()
            width = max((ord(k[-1]) - 64 + 26 * (len(k) - 1) for k in cells), default=0)
            rows.append([cells.get(chr(65 + i), "") for i in range(min(width, 26))])
        sheets[s.get("name")] = rows
    return sheets


def records(rows):
    head = rows[0]
    return [dict(zip(head, r + [""] * (len(head) - len(r)))) for r in rows[1:] if any(r)]


def norm(label):
    for L in LABELS:
        if label.strip().lower() == L.lower():
            return L
    return label.strip()


def weighted_kappa(a, b):
    """Linear-weighted Cohen's kappa on ordinal points (0, 1, 2)."""
    cats = [0, 1, 2]
    n = len(a)
    if n == 0:
        return float("nan")
    w = lambda i, j: 1 - abs(i - j) / 2
    po = sum(w(x, y) for x, y in zip(a, b)) / n
    pa, pb = Counter(a), Counter(b)
    pe = sum(w(i, j) * pa[i] * pb[j] for i in cats for j in cats) / n ** 2
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def icc21(x, y):
    """ICC(2,1): two-way random, absolute agreement, single measures, for two raters."""
    n, k = len(x), 2
    if n < 2:
        return float("nan")
    data = list(zip(x, y))
    grand = sum(x + y) / (n * k)
    rows = [sum(r) / k for r in data]
    cols = [sum(x) / n, sum(y) / n]
    ssr = k * sum((m - grand) ** 2 for m in rows)
    ssc = n * sum((m - grand) ** 2 for m in cols)
    sst = sum((v - grand) ** 2 for r in data for v in r)
    sse = sst - ssr - ssc
    msr, msc, mse = ssr / (n - 1), ssc / (k - 1), sse / ((n - 1) * (k - 1))
    den = msr + (k - 1) * mse + k * (msc - mse) / n
    return float("nan") if den == 0 else (msr - mse) / den


def bootstrap(trials, stat):
    rng = random.Random(SEED)
    vals = []
    for _ in range(B):
        v = stat([rng.choice(trials) for _ in trials])
        if v == v:
            vals.append(v)
    vals.sort()
    if not vals:
        return float("nan"), float("nan")
    return vals[int(0.025 * len(vals))], vals[min(len(vals) - 1, int(0.975 * len(vals)))]


def fmt(v, d=3):
    return "" if v != v else f"{v:.{d}f}"


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "annotation" / "TIDieR_40trials_independent_merged.xlsx"
    sheets = read_xlsx(src)
    trial_info = {r["Trial ID"]: r for r in records(sheets["Trials"])}
    order = list(trial_info)  # sheet order: batch 1/2 first, then batch 3

    labels = defaultdict(dict)  # (trial, item) -> {rater: label}
    item_names = {}
    for sheet, rater in RATERS.items():
        for r in records(sheets[sheet]):
            if not r["Trial ID"] or not r["Item no"]:
                continue
            key = (r["Trial ID"], int(float(r["Item no"])))
            item_names[key[1]] = r["Item"]
            if r["Label"]:
                labels[key][rater] = norm(r["Label"])
    unknown = {l for d in labels.values() for l in d.values() if l not in LABELS}
    if unknown:
        sys.exit(f"Unknown labels in workbook: {unknown}")

    items = sorted(item_names)
    # a trial counts as rated when both raters labelled all 12 items
    rated = [t for t in order if all(len(labels[(t, i)]) == 2 for i in items)]
    partial = [t for t in order if t not in rated and any(labels[(t, i)] for i in items)]
    if partial:
        print("warning: trials only partly rated, left out:", ", ".join(partial))

    def batch(t):
        b = trial_info[t].get("Batch", "")
        return "batch1_calibration" if b.startswith("Batch 1") else "batch2" if b.startswith("Batch 2") else "batch3_new"

    # ---------- long table ----------
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    with open(out / "tidier_labels_long.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["trial_id", "batch", "item_no", "item", "rater1_label", "rater2_label",
                    "rater1_points", "rater2_points", "agree"])
        for t in rated:
            for i in items:
                l1, l2 = labels[(t, i)]["rater1"], labels[(t, i)]["rater2"]
                w.writerow([t, batch(t), i, item_names[i], l1, l2, POINTS.get(l1, ""), POINTS.get(l2, ""),
                            int(l1 == l2)])

    # ---------- per trial ----------
    def total(t, r):
        return sum(POINTS.get(labels[(t, i)][r], 0) for i in items)

    def applicable(t, r):
        return sum(labels[(t, i)][r] != "Not applicable" for i in items)

    with open(out / "tidier_trial_scores.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["trial_id", "batch", "pedro_total", "rater1_total_0_24", "rater2_total_0_24",
                    "rater1_completeness_pct", "rater2_completeness_pct", "mean_completeness_pct",
                    "items_agreed_of_12"])
        for t in rated:
            c1 = 100 * total(t, "rater1") / (2 * applicable(t, "rater1"))
            c2 = 100 * total(t, "rater2") / (2 * applicable(t, "rater2"))
            agree = sum(labels[(t, i)]["rater1"] == labels[(t, i)]["rater2"] for i in items)
            w.writerow([t, batch(t), trial_info[t].get("PEDro total (database)", ""), total(t, "rater1"),
                        total(t, "rater2"), f"{c1:.1f}", f"{c2:.1f}", f"{(c1 + c2) / 2:.1f}", agree])

    # ---------- per item ----------
    def pts(ts, i, r):
        return [POINTS[labels[(t, i)][r]] for t in ts if labels[(t, i)][r] in POINTS
                and labels[(t, i)]["rater1" if r == "rater2" else "rater2"] in POINTS]

    with open(out / "tidier_item_metrics.csv", "w", newline="") as f:
        w = csv.writer(f)
        head = ["item_no", "item", "n_trials"]
        for r in ("rater1", "rater2"):
            head += [f"{r}_{l.lower().replace(' ', '_')}" for l in LABELS]
        head += ["not_reported_both", "not_reported_either", "completeness_pct_mean_of_raters",
                 "exact_agreement_pct", "weighted_kappa_linear"]
        w.writerow(head)
        for i in items:
            row = [i, item_names[i], len(rated)]
            comp = []
            for r in ("rater1", "rater2"):
                c = Counter(labels[(t, i)][r] for t in rated)
                row += [c[l] for l in LABELS]
                app = [POINTS[labels[(t, i)][r]] for t in rated if labels[(t, i)][r] in POINTS]
                comp.append(100 * sum(app) / (2 * len(app)) if app else float("nan"))
            nr = [(labels[(t, i)]["rater1"] == "Not reported", labels[(t, i)]["rater2"] == "Not reported")
                  for t in rated]
            agree = sum(labels[(t, i)]["rater1"] == labels[(t, i)]["rater2"] for t in rated)
            row += [sum(a and b for a, b in nr), sum(a or b for a, b in nr), fmt(sum(comp) / 2, 1),
                    fmt(100 * agree / len(rated), 1), fmt(weighted_kappa(pts(rated, i, "rater1"), pts(rated, i, "rater2")))]
            w.writerow(row)

    # ---------- summary ----------
    def stats(ts):
        a = [p for i in items for p in pts(ts, i, "rater1")]
        b = [p for i in items for p in pts(ts, i, "rater2")]
        agree = sum(labels[(t, i)]["rater1"] == labels[(t, i)]["rater2"] for t in ts for i in items)
        comp = [(total(t, r) / (2 * applicable(t, r))) for t in ts for r in ("rater1", "rater2")]
        return {"icc": icc21([total(t, "rater1") for t in ts], [total(t, "rater2") for t in ts]),
                "kappa": weighted_kappa(a, b), "agree": 100 * agree / (12 * len(ts)),
                "comp": 100 * sum(comp) / len(comp)}

    subsets = [("all_independent", rated), ("first_10_calibration", [t for t in rated if batch(t) == "batch1_calibration"])]
    subsets += [(b, [t for t in rated if batch(t) == b]) for b in ("batch2", "batch3_new")]
    with open(out / "tidier_summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["subset", "n_trials", "total_score_icc21", "icc_95ci", "weighted_kappa_linear", "kappa_95ci",
                    "exact_item_agreement_pct", "mean_completeness_pct", "completeness_95ci",
                    "rater1_mean_total", "rater2_mean_total"])
        for name, ts in subsets:
            if not ts:
                continue
            s = stats(ts)
            ci = lambda k: "[%s, %s]" % tuple(fmt(v, 3 if k != "comp" else 1) for v in bootstrap(ts, lambda x: stats(x)[k]))
            m1 = sum(total(t, "rater1") for t in ts) / len(ts)
            m2 = sum(total(t, "rater2") for t in ts) / len(ts)
            w.writerow([name, len(ts), fmt(s["icc"]), ci("icc"), fmt(s["kappa"]), ci("kappa"), fmt(s["agree"], 1),
                        fmt(s["comp"], 1), ci("comp"), fmt(m1, 2), fmt(m2, 2)])
            print(f"{name:22s} n={len(ts):2d}  ICC={fmt(s['icc'])}  wkappa={fmt(s['kappa'])}  "
                  f"agree={fmt(s['agree'], 1)}%  completeness={fmt(s['comp'], 1)}%")
    print("wrote results/tidier_*.csv")


if __name__ == "__main__":
    main()
