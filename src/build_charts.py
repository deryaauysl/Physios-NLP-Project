"""Build results/final_summary.xlsx and the slide charts (results/figures/*.png) from the CSV tables in results/run2/.

Usage: python src/build_charts.py   (needs openpyxl and matplotlib; run src/final_tables.py first)
The workbook holds the sheet Quotes_check (sentences from the papers), so it is ignored by git.
"""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
SRC, FIG = ROOT / "results/run2", ROOT / "results/figures"
SHEETS = ["PEDro_overall", "PEDro_per_trial", "PEDro_fulltext_40", "PEDro_per_item", "TIDieR_pairwise", "TIDieR_per_item",
          "TIDieR_per_trial", "TIDieR_common_view", "Models_PEDro", "Models_TIDieR", "Quotes_check"]
BLUE, ORANGE, AQUA, INK, MUTED, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e4e4e4"
SHORT = {"gemini-3.8-flash": "Gemini 3.8 Flash", "gemini-4-carbon": "Gemini 4 Carbon"}


def table(name):
    return list(csv.DictReader(open(SRC / f"{name}.csv", encoding="utf-8")))


def workbook():
    wb = Workbook(); wb.remove(wb.active)
    for name in SHEETS:
        ws = wb.create_sheet(name); data = table(name); ws.append(list(data[0]))
        for r in data:
            row = []
            for k, v in r.items():
                try: v = None if v == "" else float(v) if "." in v else int(v)
                except ValueError: pass
                row.append(v)
            ws.append(row)
        for c in ws[1]:
            c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="DCE8F7"); c.alignment = Alignment(wrap_text=True, vertical="top")
        for i, k in enumerate(data[0], 1):
            text = max(len(str(r[k])) for r in data)
            ws.column_dimensions[get_column_letter(i)].width = min(60, max(11, text + 2))
            for c in ws[get_column_letter(i)][1:]:
                if isinstance(c.value, float): c.number_format = "0.00"
                elif isinstance(c.value, str):
                    c.data_type = "s"
                    if text > 60: c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "B2"; ws.auto_filter.ref = ws.dimensions
    wb.save(ROOT / "results/final_summary.xlsx")


def frame(title, sub, size=(10, 5.6)):
    fig, ax = plt.subplots(figsize=size)
    fig.text(0.02, 0.955, title, fontsize=16, fontweight="bold", color=INK, va="center")
    fig.text(0.02, 0.895, sub, fontsize=11, color=MUTED, va="center")
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(length=0, colors=MUTED, labelsize=11); ax.set_axisbelow(True)
    return fig, ax


def save(fig, name, **k):
    fig.subplots_adjust(**{**dict(left=0.09, right=0.98, top=0.80, bottom=0.12), **k}); fig.savefig(FIG / name, dpi=200, facecolor="white"); plt.close(fig)


def bars(ax, groups, series, fmt, width=0.3):
    """series: list of (label, colour, [(value, low, high) or None])"""
    n = len(series)
    for j, (label, col, vals) in enumerate(series):
        for i, v in enumerate(vals):
            if v is None: continue
            x = i + (j - (n - 1) / 2) * (width + 0.03)
            ax.bar(x, v[0], width, color=col, label=label if i == 0 else None)
            ax.plot([x, x], v[1:], color=INK, lw=1.2)
            ax.text(x, v[2] + ax.get_ylim()[1] * 0.015, fmt(v[0]), ha="center", va="bottom", fontsize=12, color=INK,
                    bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
    ax.set_xticks(range(len(groups)), groups, color=INK); ax.grid(axis="y", color=GRID, lw=0.8); ax.set_xlim(-0.6, len(groups) - 0.4)
    if n > 1: ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(-0.01, 1.025), ncol=n, fontsize=11, labelcolor=INK, borderaxespad=0.1)


trip = lambda r, k: tuple(float(r[k + s]) for s in ("", "_CI_low", "_CI_high"))


def charts():
    FIG.mkdir(exist_ok=True); plt.rcParams["font.family"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]
    F = {(r["Set"], r["Input"]): r for r in table("PEDro_fulltext_40")}; O = {r["Set"]: r for r in table("PEDro_overall")}
    CI = "lines show 95% confidence intervals"
    fig, ax = frame("PEDro error: abstract vs full text", f"Gemini 3.8 Flash, mean absolute error in points on the 0-10 scale (lower is better); {CI}")
    ax.set_ylim(0, 7)
    bars(ax, ["Title only\n(115 trials)", "Title + abstract\n(144 trials)", "Same 40 trials:\ntitle + abstract", "Same 40 trials:\nfull text"],
         [("", BLUE, [trip(r, "MAE") for r in (O["No abstract (title only)"], O["Abstract available"], F["Full-text trials (40)", "title + abstract"], F["Full-text trials (40)", "full text"])])],
         lambda v: f"{v:.1f}", 0.5)
    save(fig, "1_pedro_error.png", left=0.05)

    I = [r for r in table("PEDro_per_item") if r["Set"].startswith("Full text")]
    fig, ax = frame("PEDro agreement by item, full text", "Gemini 3.8 Flash vs PEDro on 40 trials: share of trials with the same Yes/No answer", (10, 6.2))
    y = range(len(I)); ax.barh(y, [float(r["Agreement_pct"]) for r in I], 0.6, color=BLUE)
    for i, r in enumerate(I): ax.text(float(r["Agreement_pct"]) + 1, i, f"{float(r['Agreement_pct']) + 1e-6:.0f}%", va="center", fontsize=11, color=INK)
    ax.set_yticks(y, [f"{r['Item_no']}. {r['Item']}" for r in I], color=INK); ax.invert_yaxis(); ax.set_xlim(0, 108); ax.set_xticks([])
    ax.spines["bottom"].set_visible(False); save(fig, "2_pedro_items_fulltext.png", left=0.29, top=0.86, bottom=0.03)

    P = {r["Pair"]: r for r in table("TIDieR_pairwise")}
    prs = [("LLM - Tansu", "LLM – Tansu"), ("LLM - Guzin", "LLM – Güzin"), ("Tansu - Guzin", "Tansu – Güzin")]
    fig, ax = frame("TIDieR: who agrees with whom?", f"Gemini 3.8 Flash, 40 trials, 12 items, full text: share of items with the same label; {CI}")
    ax.set_ylim(0, 100); bars(ax, [b for _, b in prs], [("", BLUE, [trip(P[a], "Exact_agreement_pct") for a, _ in prs])], lambda v: f"{v:.0f}%", 0.45)
    save(fig, "3_tidier_pairs.png", left=0.06)

    T = sorted(table("TIDieR_per_trial"), key=lambda r: int(r["Tansu_total_0_24"]) + int(r["Guzin_total_0_24"]))
    fig, ax = frame("TIDieR total score per trial", "40 trials sorted by the two raters' mean; total score 0-24", (12, 5.8))
    x = range(len(T))
    for i, r in enumerate(T):
        v = [int(r[f"{w}_total_0_24"]) for w in ("Tansu", "Guzin", "LLM")]; ax.plot([i, i], [min(v), max(v)], color=GRID, lw=2, zorder=1)
    for w, n, c, m, d in (("Tansu", "Tansu", BLUE, "o", -0.14), ("Guzin", "Güzin", ORANGE, "s", 0.14), ("LLM", "Gemini 3.8 Flash", AQUA, "D", 0)):
        ax.scatter([i + d for i in x], [int(r[f"{w}_total_0_24"]) for r in T], s=58, color=c, marker=m, edgecolor="white", lw=1, label=n, zorder=3)
    ax.set_xticks(x, [r["Trial_ID"] for r in T], rotation=90, fontsize=9); ax.set_ylim(8, 25); ax.set_yticks(range(8, 25, 4)); ax.grid(axis="y", color=GRID, lw=0.8)
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(-0.01, 1.0), ncol=3, fontsize=11, labelcolor=INK, borderaxespad=0.1)
    save(fig, "4_tidier_trials.png", left=0.04, top=0.81, bottom=0.11)

    M, H = table("Models_PEDro"), table("Models_TIDieR"); models = list(dict.fromkeys(r["Model"] for r in M)); cols = (BLUE, ORANGE, AQUA)
    get = lambda s, m: next(r for r in M if r["Set"] == s and r["Model"] == m)
    fig, ax = frame("PEDro error by model", f"Mean absolute error in points on the 0-10 scale (lower is better); {CI}"); ax.set_ylim(0, 7)
    S = [("Trials rated by both models", "Title + abstract\n(229 trials rated by both)"), ("Full-text trials", "Full text\n(40 trials)")]
    bars(ax, [b for _, b in S], [(SHORT[m], cols[j], [trip(get(s, m), "MAE") for s, _ in S]) for j, m in enumerate(models)], lambda v: f"{v:.2f}")
    save(fig, "5_models_pedro.png", left=0.05)
    fig, ax = frame("TIDieR agreement by model", f"Share of items with the same label, 40 trials, full text; {CI}"); ax.set_ylim(0, 100)
    row = {r["Comparison"]: r for r in H}; hh = trip(P["Tansu - Guzin"], "Exact_agreement_pct")[0]
    bars(ax, ["with Tansu", "with Güzin"], [(SHORT[m], cols[j], [trip(row[m], f"{w}_agreement_pct") for w in ("Tansu", "Guzin")]) for j, m in enumerate(models)], lambda v: f"{v:.0f}%")
    ax.axhline(hh, color=MUTED, lw=1.2, ls=(0, (4, 3)), zorder=0); ax.text(0.5, 88, f"Dashed line: Tansu – Güzin {hh:.0f}%", ha="center", fontsize=11, color=MUTED)
    save(fig, "6_models_tidier.png", left=0.06)


if __name__ == "__main__":
    workbook(); charts(); print("wrote results/final_summary.xlsx and results/figures/*.png")
