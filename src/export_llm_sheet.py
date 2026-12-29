"""Add the sheet Rater_LLM (run 2, full text) to the TIDieR workbook; every other sheet is left as it is.

Usage: python src/export_llm_sheet.py   (needs openpyxl and pypdf)
Two files: the shared workbook gets labels and pages only; TIDieR_40trials_with_quotes.local.xlsx (ignored by git) also has the
quotes, because they are sentences from copyrighted papers.
The prompt does not ask for page numbers: the page is found by searching the model's quote in the PDF text.
A quote that is not found word for word gets an empty page and a note in Comment.
"""
import json, re, shutil, unicodedata, zipfile
from pathlib import Path
import openpyxl
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
XLSX = ROOT / "annotation/TIDieR_40trials_independent_merged.xlsx"
squash = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKC", s).lower())


def find_page(quote, pages):
    """First page holding the quote (or its first long part when the model joined parts with '...')."""
    parts = [p for p in (squash(x) for x in re.split(r"\.\.\.|…|\[|\]", quote)) if len(p) >= 12] or [squash(quote)]
    joined, starts = "", []
    for p in pages: starts.append(len(joined)); joined += p
    pos = [joined.find(p) for p in parts]
    if not parts[0] or min(pos) < 0: return None
    return max(i for i, s in enumerate(starts) if s <= pos[0]) + 1


def restore_cached_values(path, original):
    """openpyxl drops the stored results of formulas; put the original ones back so previews still show them."""
    values = openpyxl.load_workbook(original, data_only=True)
    names = openpyxl.load_workbook(path).sheetnames
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
        for it in zi.infolist():
            data = zi.read(it.filename)
            m = re.fullmatch(r"xl/worksheets/sheet(\d+)\.xml", it.filename)
            if m and names[int(m[1]) - 1] in values.sheetnames:  # openpyxl numbers sheet files in tab order
                ws = values[names[int(m[1]) - 1]]
                def put(c):
                    v = ws[c[2]].value
                    return c[1] + (f"<v>{v}</v>" if isinstance(v, (int, float)) else "<v></v>") + "</c>"
                data = re.sub(r'(<c r="([A-Z]+\d+)"[^>]*><f>[^<]*</f>)<v\s*(?:/>|></v>)</c>', put, data.decode("utf-8")).encode("utf-8")
            zo.writestr(it, data)
    tmp.replace(path)


def main():
    llm = {}
    for line in open(ROOT / "results/run2/raw_tidier_fulltext.jsonl", encoding="utf-8"):
        j = json.loads(line)
        if j["items"]: llm[j["trial_id"]] = (j, json.loads(re.search(r"\{.*\}", j["raw"], re.S).group(0)))
    pages = {t: [squash(p.extract_text() or "") for p in PdfReader(ROOT / f"pdfs/{t}.pdf").pages] for t in llm}
    backup = XLSX.with_suffix(".backup.xlsx")
    if not backup.exists(): shutil.copy2(XLSX, backup)
    wb = openpyxl.load_workbook(XLSX)
    if "Rater_LLM" in wb.sheetnames: del wb["Rater_LLM"]
    src = wb["Rater_Tansu"]
    ws = wb.copy_worksheet(src); ws.title = "Rater_LLM"; ws.freeze_panes = src.freeze_panes
    ws.auto_filter.ref = src.auto_filter.ref
    for rng in src.conditional_formatting:
        for rule in rng.rules: ws.conditional_formatting.add(str(rng.sqref), rule)
    wb.move_sheet(ws, wb.sheetnames.index("Rater_Guzin") + 1 - wb.sheetnames.index("Rater_LLM"))
    found = quoted = 0
    for r in range(2, ws.max_row + 1):
        t, k = ws.cell(r, 1).value, ws.cell(r, 3).value
        for c in range(5, 9): ws.cell(r, c).value = None
        if t not in llm: continue
        j, d = llm[t]
        q = (d[f"item{int(k)}"].get("quote") or "").strip()
        ws.cell(r, 5).value = j["items"][f"item{int(k)}"]
        if q:
            quoted += 1
            ws.cell(r, 6).value = q; ws.cell(r, 6).data_type = "s"
            p = find_page(q, pages[t])
            if p: found += 1; ws.cell(r, 7).value = f"PDF p. {p}"
            else: ws.cell(r, 8).value = "quote not found word for word in the PDF text"
    wb.save(XLSX)
    restore_cached_values(XLSX, backup)
    shutil.copy2(XLSX, XLSX.with_name("TIDieR_40trials_with_quotes.local.xlsx"))
    for r in range(2, ws.max_row + 1): ws.cell(r, 6).value = None
    wb.save(XLSX); restore_cached_values(XLSX, backup)
    print(f"Rater_LLM: {len(llm)} trials, {quoted} quotes, page found for {found}")


if __name__ == "__main__":
    main()
