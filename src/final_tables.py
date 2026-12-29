"""Final result tables for gemini-3.8-flash, written to results/run2/<Table>.csv. Sends no API calls.

Usage: python src/final_tables.py --part pedro|tidier|quotes|models_pedro|models_tidier   (independent, can run in parallel; quotes needs openpyxl, pypdf)
Percentages are 0-100, 95% CIs are percentile bootstrap over trials (5,000 resamples, seed 2026), two decimals.
"""
import argparse, csv, re, unicodedata
from collections import Counter
from difflib import SequenceMatcher
from evaluate import kappa
from evaluate_run2 import OUT, ROOT, boot, read
from tidier_analysis import POINTS, icc21, weighted_kappa

r2 = lambda v: "" if v != v else round(v + (1e-9 if v >= 0 else -1e-9), 2) + 0.0  # half away from zero


def write(name, data):
    with open(OUT / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    print(name, len(data), "rows")


def ci_cols(units, stat):
    p, c, row = stat(units), boot(units, stat), {}
    for k, v in p.items():
        lo, hi = c.get(k, (float("nan"),) * 2)
        row.update({k: r2(v), k + "_CI_low": r2(lo), k + "_CI_high": r2(hi)})
    return row


def pedro_stats(x):
    """x: list of (gold items 1-11, predicted items 1-11). Totals use items 2-11."""
    g, p = [sum(a[1:]) for a, _ in x], [sum(b[1:]) for _, b in x]
    e, n = [b - a for a, b in zip(g, p)], len(x)
    gi, pi = [v for a, _ in x for v in a[1:]], [v for _, b in x for v in b[1:]]
    return {"MAE": sum(map(abs, e)) / n, "Bias": sum(e) / n, "Exact_pct": 100 * sum(v == 0 for v in e) / n,
            "Within1_pct": 100 * sum(abs(v) <= 1 for v in e) / n,
            "Item_agreement_pct": 100 * sum(a == b for a, b in zip(gi, pi)) / len(gi), "Item_kappa": kappa(gi, pi), "Total_ICC": icc21(g, p)}


ITEM = ["Eligibility criteria", "Random allocation", "Concealed allocation", "Baseline similarity", "Subject blinding", "Therapist blinding",
        "Assessor blinding", "Follow-up over 85%", "Intention to treat", "Between-group comparison", "Point measures and variability"]


def item_rows(name, x):
    out = []
    for k in range(11):
        def st(z):
            g, p = [a[k] for a, _ in z], [b[k] for _, b in z]
            return {"Agreement_pct": 100 * sum(i == j for i, j in zip(g, p)) / len(g), "Kappa": kappa(g, p)}
        out.append({"Set": name, "Item_no": k + 1, "Item": ITEM[k], "N": len(x), "PEDro_yes_pct": r2(100 * sum(a[k] for a, _ in x) / len(x)),
                    "LLM_yes_pct": r2(100 * sum(b[k] for _, b in x) / len(x)), **ci_cols(x, st)})
    return out


def pedro():
    gold = {r["trial_id"]: r for r in read("data/trials.csv")}
    A = {r["trial_id"]: r for r in read("results/run2/predictions_pedro_abstract.csv")}
    F = {r["trial_id"]: r for r in read("results/run2/predictions_pedro_fulltext.csv")}
    vec = lambda r: [int(r[f"item{k}"]) for k in range(1, 12)]
    ids = [t for t in gold if gold[t]["split"] in ("pilot", "dev", "test")]
    assert len(ids) == 259 and set(ids) == set(A) and len(F) == 40
    has = lambda t: bool(gold[t]["abstract"])
    rows = []
    for t in ids:
        g, y = gold[t], int(gold[t]["pedro_total"]); a = int(A[t]["pred_total"]); f = int(F[t]["pred_total"]) if t in F else None
        row = {"Trial_ID": t, "Title": g["title"], "Year": g["year"], "Split": g["split"], "Abstract_available": "yes" if has(t) else "no",
               "Full_text_available": "yes" if t in F else "no", "PEDro_total": y, "LLM_total_abstract": a, "Diff_abstract": a - y,
               "LLM_total_fulltext": "" if f is None else f, "Diff_fulltext": "" if f is None else f - y}
        for k in range(1, 12):
            row.update({f"Item{k}_PEDro": int(g[f"item{k}"]), f"Item{k}_LLM_abstract": int(A[t][f"item{k}"]),
                        f"Item{k}_LLM_fulltext": int(F[t][f"item{k}"]) if t in F else ""})
        rows.append(row)
    write("PEDro_per_trial", rows)
    pick = lambda D, T: [(vec(gold[t]), vec(D[t])) for t in T]
    sets = [("All 259", ids)] + [(s.capitalize(), [t for t in ids if gold[t]["split"] == s]) for s in ("pilot", "dev", "test")]
    sets += [("Abstract available", [t for t in ids if has(t)]), ("No abstract (title only)", [t for t in ids if not has(t)])]
    sets += [(f"{s.capitalize()}, {n}", [t for t in ids if gold[t]["split"] == s and has(t) == h])
             for s in ("pilot", "dev", "test") for h, n in ((True, "abstract available"), (False, "title only"))]
    write("PEDro_overall", [{"Set": n, "Input": "title + abstract", "N": len(T), **ci_cols(pick(A, T), pedro_stats)} for n, T in sets])
    ft = [t for t in ids if t in F]; fa = [t for t in ft if has(t)]
    out = []
    for n, T in (("Full-text trials (40)", ft), ("Of these, abstract available", fa)):
        for inp, D in (("title + abstract", A), ("full text", F)):
            out.append({"Set": n, "Input": inp, "N": len(T), **ci_cols(pick(D, T), pedro_stats)})
        u = [(vec(gold[t]), vec(A[t]), vec(F[t])) for t in T]
        def diff(x):
            a, f = pedro_stats([(g, p) for g, p, _ in x]), pedro_stats([(g, q) for g, _, q in x])
            return {k: f[k] - a[k] for k in a}
        out.append({"Set": n, "Input": "difference (full text minus abstract)", "N": len(T), **ci_cols(u, diff)})
    write("PEDro_fulltext_40", out)
    write("PEDro_per_item", item_rows("Full text, 40 trials", pick(F, ft)) + item_rows("Abstract, same 40 trials", pick(A, ft))
          + item_rows("Abstract, all 259 trials", pick(A, ids)))


def tidier():
    PAIR = {"LLM-Tansu": "LLM - Tansu", "LLM-Guzin": "LLM - Guzin", "Tansu-Guzin": "Tansu - Guzin",
            "mean LLM-human minus human-human": "Difference: mean LLM-human minus human-human"}
    rows = {}
    for r in read("results/run2/tidier_pairs.csv"):
        s, n = {"exact": (100, "Exact_agreement_pct"), "wkappa": (1, "Weighted_kappa"), "ICC21_total": (1, "Total_ICC")}[r["metric"]]
        rows.setdefault(r["comparison"], {"Pair": PAIR[r["comparison"]], "N_trials": 40}).update(
            {n: r2(s * float(r["value"])), n + "_CI_low": r2(s * float(r["lo"])), n + "_CI_high": r2(s * float(r["hi"]))})
    write("TIDieR_pairwise", list(rows.values()))
    pred = {r["trial_id"]: r for r in read("results/run2/predictions_tidier_fulltext.csv")}
    lab, names = {}, {}
    for r in read("results/tidier_labels_long.csv"):
        i = int(r["item_no"]); names[i] = r["item"]
        lab[r["trial_id"], i] = {"LLM": POINTS.get(pred[r["trial_id"]][f"item{i}"]), "Tansu": POINTS.get(r["rater1_label"]), "Guzin": POINTS.get(r["rater2_label"])}
    trials = sorted({t for t, _ in lab})
    P = [("LLM", "Tansu"), ("LLM", "Guzin"), ("Tansu", "Guzin")]
    old = {int(r["item_no"]): r for r in read("results/run2/tidier_items.csv")}
    out = []
    for i in [*sorted(names), 0]:
        cells = [lab[t, k] for t in trials for k in ([i] if i else names)]
        row = {"Item_no": i or "all", "Item": names.get(i, "All items")}
        for a, b in P:
            v = [c for c in cells if c[a] is not None and c[b] is not None]
            row[f"{a}_{b}_agreement_pct"] = r2(100 * sum(c[a] == c[b] for c in v) / len(v))
        for h in ("Tansu", "Guzin"):
            v = [c for c in cells if c[h] is not None]
            row[f"LLM_higher_than_{h}_n"] = sum(c["LLM"] > c[h] for c in v); row[f"LLM_lower_than_{h}_n"] = sum(c["LLM"] < c[h] for c in v)
        for w in ("LLM", "Tansu", "Guzin"):
            v = [c[w] for c in cells if c[w] is not None]; row[f"{w}_mean_points_0_2"] = r2(sum(v) / len(v))
        o = old.get(i)
        row.update({"LLM_minus_raters_mean": r2(float(o["LLM_minus_human_mean_points"])), "Diff_CI_low": r2(float(o["lo"])),
                    "Diff_CI_high": r2(float(o["hi"])), "Direction": o["direction"]} if o else
                   dict.fromkeys(("LLM_minus_raters_mean", "Diff_CI_low", "Diff_CI_high"), "") | {"Direction": "; ".join(
                       f"{k}: {v} items" for k, v in Counter(x["direction"] for x in old.values()).items())})
        out.append(row)
    write("TIDieR_per_item", out)
    gold = {r["trial_id"]: r for r in read("data/trials.csv")}; out = []
    for t in trials:
        row = {"Trial_ID": t, "Title": gold[t]["title"], "Year": gold[t]["year"]}
        c = {w: [lab[t, i][w] for i in names if lab[t, i][w] is not None] for w in ("Tansu", "Guzin", "LLM")}
        row.update({f"{w}_total_0_24": sum(v) for w, v in c.items()}); row.update({f"{w}_completeness_pct": r2(100 * sum(v) / (2 * len(v))) for w, v in c.items()})
        out.append(row)
    write("TIDieR_per_trial", out)
    cells = [c for c in lab.values() if None not in c.values()]; ag = sum(c["Tansu"] == c["Guzin"] for c in cells)
    nd = {"LLM vs shared human label": ag, "humans disagree: LLM = Tansu": len(cells) - ag, "humans disagree: LLM = Guzin": len(cells) - ag}
    M = {"exact": ("exact agreement (%)", 100), "share": ("share of items (%)", 100), "wkappa": ("weighted kappa", 1), "fleiss": ("Fleiss kappa", 1), "mean_total_0_24": ("mean total (0-24)", 1)}
    write("TIDieR_common_view", [{"Comparison": r["comparison"], "Metric": M[r["metric"]][0], "N": nd.get(r["comparison"], len(cells) if r["metric"] == "fleiss" else len(trials)),
          "Value": r2(M[r["metric"]][1] * float(r["value"])), "CI_low": r2(M[r["metric"]][1] * float(r["lo"])), "CI_high": r2(M[r["metric"]][1] * float(r["hi"]))}
          for r in read("results/run2/tidier_consensus.csv")])


MODELS = ["gemini-3.8-flash", "gemini-4-carbon"]  # first = reference


def model_file(kind, task, m):
    return f"results/run2/{kind}_{task}{'' if m == MODELS[0] else '__' + m}.{'jsonl' if kind == 'raw' else 'csv'}"


def calls(task, m):
    import json
    L = [json.loads(x) for x in open(ROOT / model_file("raw", task, m), encoding="utf-8")]
    return {"API_calls": len(L), "Failed_calls": sum(not j["items"] for j in L)}


def models_pedro():
    gold = {r["trial_id"]: r for r in read("data/trials.csv")}
    vec = lambda r: [int(r[f"item{k}"]) for k in range(1, 12)]
    out = []
    for task, sets in (("pedro_fulltext", (("Full-text trials", lambda t: True),)),
                       ("pedro_abstract", (("Trials rated by both models", lambda t: True), ("Of these, abstract available", lambda t: bool(gold[t]["abstract"])),
                                           ("Of these, title only", lambda t: not gold[t]["abstract"]), ("Of these, test set", lambda t: gold[t]["split"] == "test")))):
        D = {m: {r["trial_id"]: vec(r) for r in read(model_file("predictions", task, m))} for m in MODELS}
        common = set.intersection(*(set(D[m]) for m in MODELS))  # paired comparison: only trials every model rated
        for n, keep in sets:
            T = sorted(filter(keep, common))
            for m in MODELS:
                row = {"Input": "full text (PDF)" if task == "pedro_fulltext" else "title + abstract", "Set": n, "N": len(T), "Model": m,
                       **ci_cols([(vec(gold[t]), D[m][t]) for t in T], pedro_stats)}
                def diff(x):
                    a, b = pedro_stats([(g, p) for g, p, _ in x]), pedro_stats([(g, q) for g, _, q in x])
                    return {f"{k}_minus_reference": a[k] - b[k] for k in ("MAE", "Item_kappa")}
                d = ci_cols([(vec(gold[t]), D[m][t], D[MODELS[0]][t]) for t in T], diff)
                row.update(d if m != MODELS[0] else dict.fromkeys(d, ""))
                for k in range(11):
                    row[f"Item{k + 1}_kappa"] = r2(kappa([int(gold[t][f"item{k + 1}"]) for t in T], [D[m][t][k] for t in T]))
                row.update(calls(task, m) if n in ("Full-text trials", "Trials rated by both models") else dict.fromkeys(("API_calls", "Failed_calls"), ""))
                out.append(row)
        if task == "pedro_abstract":
            # The trials a model misses are not a random sample (IDs follow the PEDro score), so its mean is not simply scaled up.
            # Estimate = reference model on all trials + paired difference on the common trials, weighted by abstract availability.
            full, ref = sorted(D[MODELS[0]]), MODELS[0]
            share = sum(bool(gold[t]["abstract"]) for t in full) / len(full)
            err = lambda t, m: sum(D[m][t][1:]) - sum(vec(gold[t])[1:]) if t in D[m] else None
            for m in MODELS:
                u = [(bool(gold[t]["abstract"]), err(t, ref), err(t, m)) for t in full]
                def est(x):
                    o = {}
                    for k, f in (("MAE", abs), ("Bias", float)):
                        o[k] = sum(f(r) for _, r, _ in x) / len(x)
                        for w, h in ((share, True), (1 - share, False)):
                            d = [f(e) - f(r) for q, r, e in x if q == h and e is not None]; o[k] += w * sum(d) / len(d)
                    return o
                n = sum(e is not None for *_, e in u)
                out.append({**dict.fromkeys(out[0], ""), "Input": "title + abstract", "N": n, "Model": m, **ci_cols(u, est),
                            "Set": f"All {len(full)} trials" if n == len(full) else f"All {len(full)} trials* (*{len(full) - n} projected)"})
    write("Models_PEDro", out)


def models_tidier():
    H = {}
    for r in read("results/tidier_labels_long.csv"):
        H.setdefault(r["trial_id"], {})[int(r["item_no"])] = (POINTS.get(r["rater1_label"]), POINTS.get(r["rater2_label"]))
    D = {m: {r["trial_id"]: [POINTS[r[f"item{i}"]] for i in range(1, 13)] for r in read(model_file("predictions", "tidier_fulltext", m))} for m in MODELS}
    T = sorted(H)
    assert all(set(D[m]) == set(T) for m in MODELS)
    def pair(x, a, b):
        v = [(c[a], c[b]) for u in x for c in u if c[a] is not None and c[b] is not None]
        ex = sum(p == q for p, q in v) / len(v)
        return 100 * ex, weighted_kappa([p for p, _ in v], [q for _, q in v])
    tot = lambda x, a: [sum(c[a] or 0 for c in u) for u in x]
    def st(x):  # columns of each cell: 0 model, 1 Tansu, 2 Guzin, 3 reference model
        o = {}
        for h, n in ((1, "Tansu"), (2, "Guzin")):
            e, k = pair(x, 0, h); o.update({f"{n}_agreement_pct": e, f"{n}_weighted_kappa": k, f"{n}_total_ICC": icc21(tot(x, 0), tot(x, h))})
        same = [c for u in x for c in u if c[1] is not None and c[1] == c[2]]
        o["Match_when_raters_agree_pct"] = 100 * sum(c[0] == c[1] for c in same) / len(same)
        o["Mean_total_0_24"] = sum(tot(x, 0)) / len(x)
        k = lambda a: (pair(x, a, 1)[1] + pair(x, a, 2)[1]) / 2
        o["Mean_kappa_with_raters"] = k(0); o["Mean_kappa_minus_reference"] = k(0) - k(3)
        return o
    out = []
    for m in MODELS:
        u = [[(D[m][t][i - 1], *H[t][i], D[MODELS[0]][t][i - 1]) for i in range(1, 13)] for t in T]
        row = {"Comparison": m, "N_trials": len(T), **ci_cols(u, st), **calls("tidier_fulltext", m)}
        if m == MODELS[0]: row.update({k: "" for k in row if k.startswith("Mean_kappa_minus_reference")})
        out.append(row)
    pw = next(r for r in read("results/run2/TIDieR_pairwise.csv") if r["Pair"] == "Tansu - Guzin")
    human = dict.fromkeys(out[0], ""); human.update({"Comparison": "Tansu - Guzin (two raters)", "N_trials": len(T)})
    for a, b in (("agreement_pct", "Exact_agreement_pct"), ("weighted_kappa", "Weighted_kappa"), ("total_ICC", "Total_ICC")):
        for c in ("", "_CI_low", "_CI_high"): human[f"Guzin_{a}{c}"] = pw[b + c]
    write("Models_TIDieR", out + [human])


def quotes():
    import openpyxl
    from pypdf import PdfReader
    sq = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKC", s).lower())
    ws = openpyxl.load_workbook(ROOT / "annotation/TIDieR_40trials_with_quotes.local.xlsx", read_only=True)["Rater_LLM"]
    bad = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[7]]
    text = {t: " ".join(" ".join((p.extract_text() or "").split()) for p in PdfReader(ROOT / f"pdfs/{t}.pdf").pages) for t in {r[0] for r in bad}}
    out = []
    for t, _, k, item, label, q, *_ in bad:
        doc, words, quote = sq(text[t]), text[t].split(), sq(q)
        # cut the quote into the longest pieces that stand word for word in the PDF; pieces under 15 characters do not count
        i, pieces = 0, []
        while i < len(quote):
            lo, hi = 0, len(quote) - i
            while lo < hi:
                m = (lo + hi + 1) // 2
                if quote[i:i + m] in doc: lo = m
                else: hi = m - 1
            if lo >= 15: pieces.append(lo); i += lo
            else: i += 1
        cover = 100 * sum(pieces) / len(quote)
        # closest passage: window with the same number of words
        n = len(q.split()); need = Counter(map(sq, q.split())); toks = list(map(sq, words))
        best = sorted(range(0, max(1, len(words) - n), 3), key=lambda s: -sum((Counter(toks[s:s + n]) & need).values()))[:12]
        sim = lambda s: SequenceMatcher(None, quote, "".join(toks[s:s + n]), autojunk=False).ratio()
        s = max(best, key=sim)
        out.append({"Trial_ID": t, "Item_no": int(k), "Item": item, "LLM_label": label, "LLM_quote": q, "Closest_PDF_passage": " ".join(words[s:s + n]),
                    "Similarity_0_100": r2(100 * sim(s)), "Quote_text_found_in_PDF_pct": r2(cover), "Pieces": len(pieces),
                    "Joined_with_ellipsis": "yes" if re.search(r"\.\.\.|…", q) else "no"})
    for r in out:
        r["Automatic_guess"] = "spacing / line-break difference" if r["Quote_text_found_in_PDF_pct"] >= 85 else "not in PDF"
    write("Quotes_check", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--part", choices=["pedro", "tidier", "quotes", "models_pedro", "models_tidier"], required=True)
    {"pedro": pedro, "tidier": tidier, "quotes": quotes, "models_pedro": models_pedro, "models_tidier": models_tidier}[ap.parse_args().part]()
