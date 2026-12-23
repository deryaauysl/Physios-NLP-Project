"""Parse the PEDro RIS export, apply metadata-level eligibility rules and freeze the split.

Usage: python src/prepare_data.py data/raw/PEDro_11112026.ris
Outputs: data/trials.csv, data/split.csv, data/split_manifest.json, results/data_flow.csv
"""
import csv, hashlib, json, random, re, sys
from pathlib import Path

SEED = 2026
N_PILOT, N_DEV = 20, 30
ITEMS = ["Eligibility criteria", "Random allocation", "Concealed allocation", "Baseline comparability",
         "Blind subjects", "Blind therapists", "Blind assessors", "Adequate follow-up",
         "Intention-to-treat analysis", "Between-group comparisons", "Point estimates and variability"]
ROOT = Path(__file__).resolve().parents[1]


def field(rec, tag):
    m = re.search(rf"^{tag}  - ?(.*)$", rec, re.M)
    return m.group(1).strip() if m else ""


def parse(path):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    rows = []
    for i, rec in enumerate(r for r in text.split("\nER  -") if "TY  -" in r):
        rn, ab = field(rec, "RN"), field(rec, "AB")
        row = {"trial_id": f"T{i+1:03d}", "title": field(rec, "TI"), "journal": field(rec, "T2"),
               "year": field(rec, "PY"), "language": field(rec, "LA"), "authors": field(rec, "AU"),
               "abstract": "" if (not ab or "Copyright release" in ab) else ab}
        row["abstract_available"] = int(bool(row["abstract"]))
        row["confirmed"] = int("has been confirmed" in rn)
        row["rated"] = int(bool(re.match(r"\d+/10", rn)))
        total = re.match(r"(\d+)/10", rn)
        row["pedro_total"] = int(total.group(1)) if total else ""
        for k, name in enumerate(ITEMS, start=1):
            m = re.search(rf"{name}: (Yes|No)", rn)
            row[f"item{k}"] = (1 if m.group(1) == "Yes" else 0) if m else ""
        if row["rated"]:  # sanity check: total equals sum of items 2-11
            assert sum(row[f"item{k}"] for k in range(2, 12)) == row["pedro_total"], row["trial_id"]
        rows.append(row)
    return rows


def main(ris):
    rows = parse(ris)
    flow = [("PEDro search export (RIS records)", len(rows))]
    for r in rows:
        t = r["title"].lower()
        if not r["rated"]:
            r["exclusion"] = "not yet rated"
        elif not r["confirmed"]:
            r["exclusion"] = "rating not confirmed"
        elif r["language"] != "English":
            r["exclusion"] = "non-English"
        else:
            r["exclusion"] = ""
    for reason in ["not yet rated", "rating not confirmed", "non-English"]:
        flow.append((f"excluded: {reason}", -sum(r["exclusion"] == reason for r in rows)))
    elig = [r for r in rows if not r["exclusion"]]
    flow.append(("eligible (confirmed, English, rated)", len(elig)))

    rng = random.Random(SEED)
    ids = sorted(r["trial_id"] for r in elig)
    rng.shuffle(ids)
    split = {i: "pilot" for i in ids[:N_PILOT]}
    split.update({i: "dev" for i in ids[N_PILOT:N_PILOT + N_DEV]})
    split.update({i: "test" for i in ids[N_PILOT + N_DEV:]})
    for r in rows:
        r["split"] = split.get(r["trial_id"], "excluded")
    for s in ["pilot", "dev", "test"]:
        sub = [r for r in elig if r["split"] == s]
        flow.append((f"{s}", len(sub)))
        flow.append((f"{s} with abstract", sum(r["abstract_available"] for r in sub)))

    (ROOT / "data").mkdir(exist_ok=True); (ROOT / "results").mkdir(exist_ok=True)
    cols = list(rows[0].keys())
    with open(ROOT / "data/trials.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
    with open(ROOT / "data/split.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["trial_id", "split"])
        for r in rows: w.writerow([r["trial_id"], r["split"]])
    test_ids = sorted(i for i, s in split.items() if s == "test")
    manifest = {"seed": SEED, "source": Path(ris).name, "n_records": len(rows),
                "counts": {s: sum(v == s for v in split.values()) for s in ["pilot", "dev", "test"]},
                "test_ids_sha256": hashlib.sha256(",".join(test_ids).encode()).hexdigest(),
                "ris_sha256": hashlib.sha256(Path(ris).read_bytes()).hexdigest()}
    (ROOT / "data/split_manifest.json").write_text(json.dumps(manifest, indent=2))
    with open(ROOT / "results/data_flow.csv", "w", newline="") as f:
        csv.writer(f).writerows([("step", "n")] + flow)
    for s, n in flow: print(f"{s:45s} {n}")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "data/raw/PEDro_11112026.ris")
