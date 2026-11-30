"""Parse Tom I (Katalog) of 'Cmentarzysko z epoki brązu w Domasławiu 10/11/12 i Chrzanowie 4'
(Zarzycka-Anioła et al. 2022, DOI 10.23858/Wr/k/009, CC BY-SA 3.0 PL) into one record per feature.

Input: the text layer of the PDF (pdftotext -layout). Output: data/features.json and data/features.csv.
Deterministic: only fields the catalogue states in a fixed form are parsed; the description is kept verbatim.
"""
import csv, json, re, sys
from pathlib import Path

src, outdir = Path(sys.argv[1]), Path(sys.argv[2])
text = src.read_text(encoding="utf-8")

# drop running heads / page numbers that pdftotext interleaves with the catalogue
lines = []
for ln in text.splitlines():
    s = ln.strip()
    if re.match(r"^\d+\s+Cmentarzysko z epoki brązu", s) or re.match(r"^Katalog .*\s\d+$", s):
        continue
    if re.fullmatch(r"\d{1,3}", s):
        continue
    lines.append(ln.rstrip())

HEAD = re.compile(r"^\s*Obiekt\s+([0-9A-Z]+[a-z]?)\s+–\s+(.*)$")
start = next(i for i, l in enumerate(lines) if HEAD.match(l))
blocks, cur = [], None
for l in lines[start:]:
    m = HEAD.match(l)
    if m:
        if cur: blocks.append(cur)
        cur = {"id": m.group(1), "head": m.group(2).strip(), "body": []}
    elif cur is not None:
        cur["body"].append(l.strip())
if cur: blocks.append(cur)

def field(body, label):
    """A 'Label: value' paragraph, joined across wrapped lines until the next label/blank."""
    out, on = [], False
    for l in body:
        if l.startswith(label + ":"):
            on = True; out.append(l[len(label) + 1:].strip()); continue
        if on:
            if not l or re.match(r"^(Inwentarz|Charakterystyka zmarłych|Chronologia zespołu|Chronologia):", l):
                break
            out.append(l)
    return join(out) or None

def join(parts):
    s = ""
    for p in parts:
        if s.endswith("-") and p[:1].islower():
            s = s[:-1] + p          # de-hyphenate a wrapped word
        else:
            s = (s + " " + p).strip()
    return s

feats = []
for b in blocks:
    head = b["head"]
    squares = [{"ar": a, "quarter": q} for a, q in re.findall(r"ar\s+([0-9A-Z]+[a-z]*),\s*ćw\.\s*([A-Za-z])", head)]
    plates = re.findall(r"tabl\.\s*([^)]+)\)", head)
    body = [l for l in b["body"]]
    nonempty = [l for l in body if l]
    kind = nonempty[0] if nonempty else None
    labels = ("Inwentarz:", "Charakterystyka zmarłych:", "Chronologia zespołu:", "Chronologia:")
    desc_lines = []
    for l in nonempty[1:]:
        if l.startswith(labels): break
        desc_lines.append(l)
    desc = join(desc_lines)
    depth = re.search(r"(\d{3},\d{2})\s*m\s*n\.p\.m\.", desc or "")
    dims = re.search(r"wymiara\w*\s+(\d+)\s*×\s*(\d+)\s*cm", desc or "")
    chron = field(body, "Chronologia zespołu") or field(body, "Chronologia")
    c14 = re.search(r"14C:\s*([^,;]+?\(\d+,\d%\))", chron or "")
    site = "Domasław 10/11/12" if b["id"][0].isdigit() else "Chrzanów 4"
    kl = (kind or "").lower()
    feats.append({
        "id": b["id"], "site": site,
        "grid": squares, "plates": plates[0].strip() if plates else None,
        "type": kind,
        "is_grave": kl.startswith("grób"),
        "rite": ("popielnicowy" if "popielnicow" in kl and "bezpopielnicow" not in kl else
                 "bezpopielnicowy" if "bezpopielnicow" in kl and "popielnicowy i" not in kl else
                 "mixed" if "popielnicowy i bezpopielnicowy" in kl else None),
        "depth_m_asl": float(depth.group(1).replace(",", ".")) if depth else None,
        "size_cm": [int(dims.group(1)), int(dims.group(2))] if dims else None,
        "description": desc,
        "inventory": field(body, "Inwentarz"),
        "deceased": field(body, "Charakterystyka zmarłych"),
        "chronology": chron,
        "c14": c14.group(1).strip() if c14 else None,
    })

outdir.mkdir(parents=True, exist_ok=True)
(outdir / "features.json").write_text(json.dumps(feats, ensure_ascii=False, indent=1), encoding="utf-8")
with open(outdir / "features.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    cols = ["id", "site", "grid", "plates", "type", "is_grave", "rite", "depth_m_asl", "size_cm",
            "inventory", "deceased", "chronology", "c14", "description"]
    w.writerow(cols)
    for x in feats:
        w.writerow([";".join(f"{g['ar']}/{g['quarter']}" for g in x["grid"]) if k == "grid" else
                    ("x".join(map(str, x[k])) if k == "size_cm" and x[k] else x[k]) for k in cols])
print(len(feats), "features")
