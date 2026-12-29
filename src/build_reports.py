"""Write results/final_summary.md (English), results/takim_ozeti.md and .docx (Turkish). Every number is read from results/run2/*.csv.

Usage: python src/build_reports.py   (needs python-docx; run src/final_tables.py first)
"""
import csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
T = lambda n: list(csv.DictReader(open(ROOT / f"results/run2/{n}.csv", encoding="utf-8")))
pick = lambda rows, **k: next(r for r in rows if all(r[a].startswith(b) for a, b in k.items()))
FL, CA = "gemini-3.8-flash", "gemini-4-carbon"

O, F, I, P, TI, C, MP, MT, Q = map(T, ("PEDro_overall", "PEDro_fulltext_40", "PEDro_per_item", "TIDieR_pairwise", "TIDieR_per_item",
                                    "TIDieR_common_view", "Models_PEDro", "Models_TIDieR", "Quotes_check"))
allp, ab, ti, te = (pick(O, Set=s) for s in ("All 259", "Abstract available", "No abstract", "Test"))
f_abs, f_full, f_diff = (pick(F, Set="Full-text trials", Input=s) for s in ("title", "full", "difference"))
LT, LG, TG, PD = (pick(P, Pair=s) for s in ("LLM - Tansu", "LLM - Guzin", "Tansu - Guzin", "Difference"))
com = lambda c, m="": pick(C, Comparison=c, Metric=m)
same, sideT, sideG, fl2, fl3, fld = (com("LLM vs shared", "exact"), com("humans disagree: LLM = Tansu"), com("humans disagree: LLM = Guzin"),
                                     com("2 humans", "Fleiss"), com("2 humans + LLM"), com("change when"))
mean = {w: com(w, "mean total")["Value"] for w in ("LLM", "Tansu", "Guzin")}
mpf = {m: pick(MP, Set="Full-text", Model=m) for m in (FL, CA)}
mpc = {m: pick(MP, Set="Trials rated by both", Model=m) for m in (FL, CA)}
est = pick(MP, Set="All 259 trials*", Model=CA)
mt = {m: pick(MT, Comparison=m) for m in (FL, CA)}
fail = {m: sum(int(r["Failed_calls"]) for r in (mpf[m], mpc[m], mt[m])) for m in (FL, CA)}
missing = int(allp["N"]) - int(mpc[CA]["N"])
up = [r for r in TI if r["Direction"] == "LLM higher"]; down = [r for r in TI if r["Direction"] == "LLM lower"]
up.sort(key=lambda r: -float(r["LLM_minus_raters_mean"]))
real = lambda r, k: float(r[k + "_CI_low"]) > 0 or float(r[k + "_CI_high"]) < 0
assert float(f_full["MAE"]) < 1 < float(allp["MAE"]) and not real(mpf[CA], "MAE_minus_reference") and not real(PD, "Exact_agreement_pct")
assert not real(mt[CA], "Mean_kappa_minus_reference") and real(mpc[CA], "MAE_minus_reference")
n2 = lambda v: f"{float(v):.2f}"
ci = lambda r, k: f"{n2(r[k])} [{n2(r[k + '_CI_low'])}, {n2(r[k + '_CI_high'])}]"


def md_table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows])


def english():
    K = [("MAE", "MAE [95% CI]"), ("Bias", "Bias"), ("Exact_pct", "Exact %"), ("Within1_pct", "Within 1 pt %"), ("Item_agreement_pct", "Item agreement %"), ("Item_kappa", "Item kappa"), ("Total_ICC", "Total ICC")]
    prow = lambda r: [ci(r, "MAE")] + [n2(r[k]) if r[k] != "" else "–" for k, _ in K[1:]]
    head = [h for _, h in K]
    return f"""# Final summary: LLM ratings of PEDro and TIDieR

Reference model: Gemini 3.8 Flash. Zero-shot, one call per trial, temperature 0, JSON with a quote per item. The model never saw PEDro
scores. MAE is in points on the 0–10 PEDro scale; 95% CIs are bootstrap over trials (5,000 resamples, seed 2026). All tables with all
columns: `results/run2/*.csv`. Charts: `results/figures/`.

## Hypothesis 1: PEDro

From title and abstract alone, the model could not reproduce PEDro scores: over all {allp['N']} rated trials the mean absolute error was
{ci(allp, 'MAE')} points, and the model scored too low (bias {n2(allp['Bias'])}). The error was {n2(ab['MAE'])} where an abstract was available
(n = {ab['N']}) and {n2(ti['MAE'])} where only the title was available (n = {ti['N']}). With the full text of {f_full['N']} trials the error was
{ci(f_full, 'MAE')}, against {n2(f_abs['MAE'])} from the abstract of the same trials (difference {ci(f_diff, 'MAE')}). Item agreement
rose from {n2(f_abs['Item_agreement_pct'])}% to {n2(f_full['Item_agreement_pct'])}% and kappa from {n2(f_abs['Item_kappa'])} to {n2(f_full['Item_kappa'])};
{n2(f_full['Within1_pct'])}% of totals were within one point of PEDro.

**Title and abstract, all rated trials**

{md_table(["Trials", "n"] + head, [[r['Set'], r['N']] + prow(r) for r in O[:6]])}

**Same 40 trials, abstract vs full text**

{md_table(["Input", "n"] + head, [[r['Input'], r['N']] + prow(r) for r in (f_abs, f_full, f_diff)])}

**Agreement by item, full text (40 trials).** Kappa is "–" or 0 where almost all trials have the same answer.

{md_table(["Item", "PEDro yes %", "LLM yes %", "Agreement %", "Kappa"], [[f"{r['Item_no']}. {r['Item']}", n2(r['PEDro_yes_pct']), n2(r['LLM_yes_pct']), n2(r['Agreement_pct']), n2(r['Kappa']) if r['Kappa'] else '–'] for r in I if r['Set'].startswith('Full text')])}

## Hypothesis 2: TIDieR

On {LT['N_trials']} full-text trials the model agreed with the two physiotherapists on {n2(LT['Exact_agreement_pct'])}% (Tansu) and {n2(LG['Exact_agreement_pct'])}%
(Güzin) of the items; the two raters agreed with each other on {n2(TG['Exact_agreement_pct'])}%. Item agreement between model and raters was not
clearly different from agreement between raters (mean kappa difference {ci(PD, 'Weighted_kappa')}), but agreement on total scores was lower
(ICC difference {ci(PD, 'Total_ICC')}). The model was more generous: mean total {n2(mean['LLM'])} of 24, raters {n2(mean['Tansu'])} and {n2(mean['Guzin'])}. It scored higher on
{len(up)} of 12 items and lower on {len(down)} ({down[0]['Item']}). Where both raters gave the same label ({same['N']} items), the model gave it too in
{n2(same['Value'])}% [{n2(same['CI_low'])}, {n2(same['CI_high'])}]. Where they differed ({sideT['N']} items), it matched Tansu in {n2(sideT['Value'])}% and Güzin in
{n2(sideG['Value'])}%. Fleiss' kappa was {n2(fl2['Value'])} for the two raters and {n2(fl3['Value'])} with the model as third rater (change {n2(fld['Value'])}
[{n2(fld['CI_low'])}, {n2(fld['CI_high'])}]). "Unclear" counts as "Partial".

{md_table(["Pair", "Exact agreement % [95% CI]", "Weighted kappa [95% CI]", "Total-score ICC [95% CI]"], [[r['Pair'].replace('Guzin', 'Güzin'), ci(r, 'Exact_agreement_pct'), ci(r, 'Weighted_kappa'), ci(r, 'Total_ICC')] for r in (LT, LG, TG)])}

## Model comparison

Gemini 4 Carbon, a larger model, was not clearly better with full texts. Its PEDro error was {n2(mpf[CA]['MAE'])} against {n2(mpf[FL]['MAE'])} (paired difference
{ci(mpf[CA], 'MAE_minus_reference')}), and its mean TIDieR kappa with the raters was {n2(mt[CA]['Mean_kappa_with_raters'])} against {n2(mt[FL]['Mean_kappa_with_raters'])} (difference
{ci(mt[CA], 'Mean_kappa_minus_reference')}). Its mean TIDieR total ({n2(mt[CA]['Mean_total_0_24'])}) was closer to the raters' than Flash's ({n2(mt[FL]['Mean_total_0_24'])}). From abstracts both models
failed; Carbon's error was {n2(abs(float(mpc[CA]['MAE_minus_reference'])))} points smaller on the {mpc[CA]['N']} trials rated by both, and this came only from trials without an abstract.

**PEDro**

{md_table(["Input", "Trials", "n", "Model"] + head + ["MAE difference to Flash [95% CI]"], [[r['Input'], r['Set'], r['N'], r['Model']] + prow(r) + [ci(r, 'MAE_minus_reference') if r['MAE_minus_reference'] else '–'] for r in MP])}

\\* {mpc[CA]['N']} trials rated, {missing} projected (Flash's result on all trials plus the paired difference on the common trials).

**TIDieR (40 trials, full text)**

{md_table(["Rater", "Agreement with Tansu %", "Kappa", "ICC", "Agreement with Güzin %", "Kappa", "ICC", "Match when raters agree %", "Mean total (0–24)"],
[[m] + [n2(mt[m][k]) for k in ("Tansu_agreement_pct", "Tansu_weighted_kappa", "Tansu_total_ICC", "Guzin_agreement_pct", "Guzin_weighted_kappa", "Guzin_total_ICC", "Match_when_raters_agree_pct", "Mean_total_0_24")] for m in (FL, CA)]
+ [["Tansu – Güzin", "–", "–", "–", n2(TG['Exact_agreement_pct']), n2(TG['Weighted_kappa']), n2(TG['Total_ICC']), "–", f"{n2(mean['Tansu'])} / {n2(mean['Guzin'])}"]])}

**Failed calls**

{md_table(["Model", "Failed calls", "Trials without a result"], [[FL, fail[FL], 0], [CA, fail[CA], f"{missing} (abstract task)"]])}

## Limits

The 40 full-text trials are dev and pilot trials, not test trials. One run per trial and model; the models may have seen some papers
in training. {len(Q)} of the TIDieR quotes were not found word for word in the PDFs; an automatic check puts {sum(r['Automatic_guess'] != 'not in PDF' for r in Q)} down to spacing, symbols or shortening and
could not find {sum(r['Automatic_guess'] == 'not in PDF' for r in Q)}. They still need a manual check. {139} rater disagreements are not yet resolved, so there is no independent consensus label.
"""


TR = {"Why": "gerekçe", "Who provided": "kim uyguladı", "How": "nasıl sunuldu", "Where": "nerede", "When and how much": "ne zaman ve ne kadar", "Tailoring": "kişiye uyarlama",
      "Modifications": "çalışma sırasında yapılan değişiklikler", "How well: planned": "uyumun planlanması", "How well: actual": "gerçekleşen uyum"}


def turkish():
    d1 = lambda v: f"{abs(float(v)) + 1e-6:.1f}".replace(".", ","); d2 = lambda v: f"{float(v):.2f}".replace(".", ","); pc = lambda v: f"%{float(v) + 1e-6:.0f}"
    return f"""# LLM sonuçlarımızın özeti

Hocam, LLM sonuçlarımızın özeti aşağıda. LLM, metin okuyup soru yanıtlayan yapay zekâ modeli demek; biz Google'ın Gemini 3.8 Flash modelini kullandık.

## Projenin amacı

Bir yapay zekâ modeli, telerehabilitasyon makalelerini uzmanlar gibi puanlayabilir mi? Bunu iki ölçekte denedik: çalışmanın kalitesi için PEDro, tedavinin ne kadar açık anlatıldığı için TIDieR. Modele PEDro puanlarını hiç göstermedik.

## 1. PEDro: model gerçek puanı bulabiliyor mu?

**Kısa cevap: Özetten hayır, makalenin tamamını okuyunca büyük ölçüde evet.**

- **Sadece başlık ve özetle ({allp['N']} makale):** Model 10 üzerinden ortalama {d1(allp['MAE'])} puan yanıldı ve hep düşük puan verdi. Özeti olan {ab['N']} makalede yanılma {d1(ab['MAE'])}, özeti olmayan {ti['N']} makalede {d1(ti['MAE'])} puan.
- **Tam metinle ({f_full['N']} makale):** Ortalama yanılma {d1(f_full['MAE'])} puana indi. Aynı makalelerde özetle {d1(f_abs['MAE'])} puandı.
- Tam metinle makalelerin {pc(f_full['Within1_pct'])}'ında model, gerçek puana en fazla 1 puan uzakta kaldı.
- Tek tek maddelerde PEDro ile aynı cevabı verme oranı {pc(f_abs['Item_agreement_pct'])}'ten {pc(f_full['Item_agreement_pct'])}'a çıktı. En zayıf madde "tedavi niyetine göre analiz" ({pc(pick(I, Set='Full text', Item_no='9')['Agreement_pct'])}).

Yani asıl sorun, gereken bilginin çoğu zaman özette yazmaması.

## 2. TIDieR: model sizinle ne kadar uyuşuyor?

**Kısa cevap: Madde madde bakınca, iki hocamızın birbiriyle uyuştuğu kadar uyuşuyor; ama toplamda daha cömert puan veriyor.** (40 makale, tam metin)

- **Aynı etiketi verme oranı:** model ile Tansu Hoca {pc(LT['Exact_agreement_pct'])}, model ile Güzin Hoca {pc(LG['Exact_agreement_pct'])}, iki hocamız kendi arasında {pc(TG['Exact_agreement_pct'])}.
- **Kappa** (iki puanlayıcının tesadüfün ötesinde ne kadar uyuştuğu, 1 = tam uyum): sırasıyla {d2(LT['Weighted_kappa'])}, {d2(LG['Weighted_kappa'])} ve {d2(TG['Weighted_kappa'])}.
- **Toplam puan (24 üzerinden):** model {d1(mean['LLM'])}, Tansu Hoca {d1(mean['Tansu'])}, Güzin Hoca {d1(mean['Guzin'])}.
- **Daha cömert olduğu maddeler:** 12 maddenin {len(up)}'inde, en çok "{TR[up[0]['Item']]}" ve "{TR[up[1]['Item']]}". **Daha sert olduğu tek madde:** "{TR[down[0]['Item']]}".
- **Ortak kanı:** İki hocamızın aynı etiketi verdiği yerlerde model de {pc(same['Value'])} oranında aynısını dedi. Ayrıştığınız yerlerde {pc(sideT['Value'])} Tansu Hoca, {pc(sideG['Value'])} Güzin Hoca ile aynı etiketi verdi. Bu, kimin haklı olduğunu göstermez.

## 3. Daha büyük bir model daha mı iyi?

Aynı işi daha büyük bir modele (Gemini 4 Carbon) de yaptırdık. Tam metinde PEDro yanılması {d2(mpf[CA]['MAE'])} puan, ilk modelde {d2(mpf[FL]['MAE'])}; bu fark tesadüf olabilecek kadar küçük. TIDieR'de madde uyumu da neredeyse aynı, ama Carbon'un ortalama toplam puanı ({d1(mt[CA]['Mean_total_0_24'])}) sizinkilere daha yakın. Bu yüzden ilk model şimdilik yeterli görünüyor.

## Dikkat edilmesi gerekenler

- Tam metin sonuçları sadece 40 makaleye dayanıyor. Bunlar, sonucu bağımsız sınamak için ayırdığımız test makalelerinden değil.
- Carbon özetle {allp['N']} makalede yaklaşık {d1(est['MAE'])} puan yanıldı ({mpc[CA]['N']} makale puanlandı, {missing} makale oranlandı).
- Modelin TIDieR için gösterdiği {len(Q)} alıntı PDF'te kelimesi kelimesine bulunamadı. Çoğu yazım veya satır farkı gibi duruyor; {sum(r['Automatic_guess'] == 'not in PDF' for r in Q)} tanesi hiç bulunamadı. Hepsine elle bakılması gerekiyor.

## Sonraki adımlar

- Sizin farklı etiket verdiğiniz 139 maddede ortak karara varmanız; böylece modeli bu kararla da karşılaştırabiliriz.
- Listedeki {len(Q)} alıntının kontrol edilmesi.
- Mümkünse test grubundan 40–50 makalenin PDF'ini bulup tam metin sonucunu orada da sınamak.
"""


def docx(md, path):
    from docx import Document
    from docx.shared import Cm, Pt
    d = Document(); s = d.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(1.8)
    st = d.styles["Normal"]; st.font.name, st.font.size = "Calibri", Pt(11); st.paragraph_format.space_after = Pt(5)
    for line in filter(None, map(str.strip, md.splitlines())):
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#")); p = d.add_heading(line.lstrip("# "), level); p.paragraph_format.space_before = Pt(9 if level > 1 else 0); p.paragraph_format.space_after = Pt(3); continue
        p = d.add_paragraph(style="List Bullet" if line.startswith("- ") else None)
        if line.startswith("- "): p.paragraph_format.space_after = Pt(2)
        for i, part in enumerate(re.split(r"\*\*", line.removeprefix("- "))): p.add_run(part).bold = bool(i % 2)
    d.core_properties.title, d.core_properties.author = "LLM sonuçlarımızın özeti", "Team 21"
    d.save(path)


if __name__ == "__main__":
    (ROOT / "results/final_summary.md").write_text(english(), encoding="utf-8")
    t = turkish(); (ROOT / "results/takim_ozeti.md").write_text(t, encoding="utf-8"); docx(t, ROOT / "results/takim_ozeti.docx")
    print("wrote results/final_summary.md, takim_ozeti.md, takim_ozeti.docx |", len(t.split()), "words in the Turkish summary")
