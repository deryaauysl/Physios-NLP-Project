"""Non-LLM reference baselines for PEDro item/total prediction (title + abstract input).

B0 majority      : per-item majority label from pilot+dev, same for every trial.
B1 keyword-strict: Yes only if a criterion keyword is found in title/abstract (PEDro rule: no evidence -> no point).
B2 keyword+prior : Yes if keyword found, otherwise the pilot+dev majority label.
B3 constant      : predicts the pilot+dev median total for every trial (no item decisions).

Usage: python src/baselines.py
Outputs: results/predictions_<system>.csv
"""
import csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ITEMS = [f"item{k}" for k in range(1, 12)]

# Rules written from the PEDro criterion wording (Appendix 1); checked on pilot+dev only.
RULES = {
    "item1": r"inclusion criteria|eligib|were included if|exclusion criteria",
    "item2": r"randomi[sz]|randomly (assigned|allocated)|random allocation",
    "item3": r"conceal|sealed|opaque envelope|central(ly|ized|ised)? randomi|third party|independent (researcher|person) .{0,40}(allocat|randomi)",
    "item4": r"baseline (characteristics )?(were )?(similar|comparable|no significant)|no (significant )?differences? .{0,40}baseline|homogeneous at baseline",
    "item5": r"double[- ]blind|triple[- ]blind|participants were blind|patients were blind|blinded participants|sham",
    "item6": r"triple[- ]blind|therapists? (were )?blind|blinded therapist",
    "item7": r"assessor|evaluator|outcome[s]? (were )?(assessed|measured) by (a )?blind|single[- ]blind|double[- ]blind|triple[- ]blind|blinded (assessment|outcome)",
    "item8": r"retention|completed the (study|trial|intervention)|drop[- ]?out|lost to follow|follow[- ]up rate|attrition",
    "item9": r"intention[- ]to[- ]treat|\bitt\b",
    "item10": r"between[- ]group|between the groups|group[- ]by[- ]time|interaction|compared (with|to) the control|than the control|than (the )?(usual|conventional)|versus|\bvs\.?\b",
    "item11": r"95% ?ci|confidence interval|mean difference|effect size|\bsd\b|±|standard deviation|\(\d+(\.\d+)? to \d+",
}


def load():
    rows = list(csv.DictReader(open(ROOT / "data/trials.csv", encoding="utf-8")))
    return [r for r in rows if r["split"] != "excluded"]


def majority(rows):
    ref = [r for r in rows if r["split"] in ("pilot", "dev")]
    return {i: int(sum(int(r[i]) for r in ref) * 2 >= len(ref)) for i in ITEMS}


def predict(rows, system, maj):
    out = []
    for r in rows:
        text = (r["title"] + " " + r["abstract"]).lower()
        p = {"trial_id": r["trial_id"], "split": r["split"], "abstract_available": r["abstract_available"]}
        for i in ITEMS:
            hit = bool(re.search(RULES[i], text))
            p[f"{i}_evidence"] = re.search(RULES[i], text).group(0) if hit else ""
            if system == "B0_majority":
                p[i] = maj[i]
            elif system == "B1_keyword_strict":
                p[i] = int(hit)
            else:
                p[i] = 1 if hit else maj[i]
        p["pred_total"] = sum(p[f"item{k}"] for k in range(2, 12))
        out.append(p)
    return out


def main():
    rows = load(); maj = majority(rows)
    print("pilot+dev majority labels:", maj)
    ref = sorted(int(r["pedro_total"]) for r in rows if r["split"] in ("pilot", "dev"))
    median = ref[len(ref) // 2]
    print("pilot+dev median total:", median)
    for system in ["B0_majority", "B1_keyword_strict", "B2_keyword_prior", "B3_constant_median"]:
        if system == "B3_constant_median":
            preds = [dict({"trial_id": r["trial_id"], "split": r["split"], "abstract_available": r["abstract_available"]},
                          **{i: "" for i in ITEMS}, pred_total=median) for r in rows]
        else:
            preds = predict(rows, system, maj)
        with open(ROOT / f"results/predictions_{system}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(preds[0].keys())); w.writeheader(); w.writerows(preds)
        print("wrote", system)


if __name__ == "__main__":
    main()
