"""Schematic GeoJSON for the Domasław 10/11/12 + Chrzanów 4 catalogue.

The published volumes carry NO georeferenced plan (the authors announce the general
plan for a later volume). Each feature is located only by its excavation-grid square
("ar", 10 x 10 m) and quarter. This script draws those squares on a SCHEMATIC grid:
  * Domasław: rows 25-37 x columns a<d..u>; row grows southwards, column eastwards;
  * Chrzanów: sections B-F, squares 1-100 in rows of ten, each section its own block;
  * blocks anchored near the two villages, north-up, 10 m per square.
Relative positions inside a block follow the catalogue; absolute position, orientation
and the arrangement of blocks are NOT surveyed. Every feature carries `schematic: true`.
Quarters are not used (their layout is not stated in the volumes): features sharing a
square are spread deterministically inside it.
"""
import hashlib, html, json, math, re, sys
from pathlib import Path

root = Path(sys.argv[1])
feats = json.loads((root / "data/features.json").read_text(encoding="utf-8"))

M_LAT = 1 / 111_320.0                      # degrees per metre (latitude)
def m_lon(lat): return 1 / (111_320.0 * math.cos(math.radians(lat)))

# anchors: top-left corner of each schematic block (approximate, between the villages)
DOM_ANCHOR = (51.0085, 16.9445)            # Domasław 10/11/12
CHR_ANCHOR = (51.0010, 16.9335)            # Chrzanów 4, section B; C-F follow eastwards
SQ = 10.0                                  # metres per "ar" square

def dom_cell(code):
    m = re.fullmatch(r"(\d+)a([a-z])", code)
    if not m: return None
    row, col = int(m.group(1)) - 25, ord(m.group(2)) - ord("d")
    return ("Domasław 10/11/12", DOM_ANCHOR, row, col)

SECTIONS = "BCDEF"
def chr_cell(code):
    m = re.fullmatch(r"([A-F])(\d+)", code)
    if not m or m.group(1) not in SECTIONS: return None
    n = int(m.group(2)) - 1
    k = SECTIONS.index(m.group(1))
    row, col = n // 10, n % 10 + k * 13          # 10 squares + 3 empty between sections
    return (f"Chrzanów 4, odcinek {m.group(1)}", CHR_ANCHOR, row, col)

def cell(code, site):
    return dom_cell(code) if site.startswith("Dom") else chr_cell(code)

def square_poly(anchor, row, col):
    lat0, lon0 = anchor; dl = m_lon(lat0)
    n, w = lat0 - row * SQ * M_LAT, lon0 + col * SQ * dl
    s, e = n - SQ * M_LAT, w + SQ * dl
    return [[[w, n], [e, n], [e, s], [w, s], [w, n]]]

def spot(anchor, row, col, key, i, k):
    """deterministic position inside the square for the i-th of k features"""
    lat0, lon0 = anchor; dl = m_lon(lat0)
    h = int(hashlib.sha1(key.encode()).hexdigest()[:8], 16)
    ang = (i / max(k, 1)) * 2 * math.pi + (h % 360) * math.pi / 180
    r = 0.0 if k == 1 else 1.5 + 2.0 * ((h >> 9) % 100) / 100
    y = row * SQ + SQ / 2 + r * math.sin(ang)
    x = col * SQ + SQ / 2 + r * math.cos(ang)
    return [round(lon0 + x * dl, 7), round(lat0 - y * M_LAT, 7)]

def phase(chron):
    m = re.search(r"\((?:[^()]*?)(Ha[AB]\d?(?:/Ha[AB]\d)?|BD(?:/HaA1)?)", chron or "")
    return m.group(1) if m else None

def period(chron):
    m = re.match(r"\s*([IV]+(?:/[IV]+)?)\s*EB", chron or "")
    return m.group(1) if m else None

# group features by their first square to spread them
by_sq = {}
for f in feats:
    if f["grid"]:
        c = cell(f["grid"][0]["ar"], f["site"])
        if c: by_sq.setdefault((c[0], c[2], c[3]), []).append(f)

points, squares = [], {}
for (blk, row, col), group in by_sq.items():
    anchor = DOM_ANCHOR if blk.startswith("Dom") else CHR_ANCHOR
    for i, f in enumerate(sorted(group, key=lambda x: x["id"])):
        rite = f["rite"] or ("inne" if not f["is_grave"] else "nieokreślony")
        points.append({"type": "Feature",
            "geometry": {"type": "Point", "coordinates": spot(anchor, row, col, f["id"], i, len(group))},
            "properties": {
                "obiekt": f["id"], "stanowisko": f["site"], "blok": blk,
                "ar": ", ".join(f"{g['ar']} ćw. {g['quarter']}" for g in f["grid"]),
                "typ": f["type"], "grob": f["is_grave"], "obrzadek": rite,
                "faza": phase(f["chronology"]), "okres": period(f["chronology"]),
                "chronologia": f["chronology"], "c14": f["c14"],
                "glebokosc_m_npm": f["depth_m_asl"], "tablice": f["plates"],
                "tablica": (re.match(r"\s*(\d+)", f["plates"] or "") or [None, None])[1],
                "zmarli": f["deceased"], "schematic": True}})
    squares[(blk, row, col)] = {"type": "Feature",
        "geometry": {"type": "Polygon", "coordinates": square_poly(anchor, row, col)},
        "properties": {"blok": blk, "ar": group[0]["grid"][0]["ar"], "obiekty": len(group), "schematic": True}}

sites = [
  {"type": "Feature", "geometry": {"type": "Point", "coordinates": [16.9562049, 51.0108924]},
   "properties": {"nazwa": "Domasław (wieś)", "uwagi": "village centre (OpenStreetMap)"}},
  {"type": "Feature", "geometry": {"type": "Point", "coordinates": [16.9300661, 50.9934214]},
   "properties": {"nazwa": "Chrzanów (wieś)", "uwagi": "village centre (OpenStreetMap)"}}]

def fc(features, name):
    return {"type": "FeatureCollection", "name": name,
            "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}},
            "features": features}

out = root / "datasets"; out.mkdir(exist_ok=True)
(out / "obiekty.geojson").write_text(json.dumps(fc(points, "obiekty"), ensure_ascii=False), encoding="utf-8")
(out / "siatka_arowa.geojson").write_text(json.dumps(fc(list(squares.values()), "siatka_arowa"), ensure_ascii=False), encoding="utf-8")
(out / "wsie.geojson").write_text(json.dumps(fc(sites, "wsie"), ensure_ascii=False), encoding="utf-8")

# one HTML card per feature, for the detail panel
cards = root / "obiekty"; cards.mkdir(exist_ok=True)
def esc(s): return html.escape(s or "")
for f in feats:
    rows = [("Stanowisko", f["site"]), ("Lokalizacja", ", ".join(f"ar {g['ar']}, ćw. {g['quarter']}" for g in f["grid"])),
            ("Tablice", f["plates"]), ("Typ", f["type"]), ("Inwentarz", f["inventory"]),
            ("Charakterystyka zmarłych", f["deceased"]), ("Chronologia", f["chronology"])]
    body = "".join(f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in rows if v)
    (cards / f"{f['id']}.html").write_text(
        f"<article><h3>Obiekt {esc(f['id'])}</h3><table>{body}</table>"
        f"<p>{esc(f['description'])}</p>"
        f"<p class=\"src\">Źródło: Zarzycka-Anioła et al. 2022, Tom I – Katalog (DOI 10.23858/Wr/k/009), CC BY-SA 3.0 PL.</p></article>\n",
        encoding="utf-8")

unplaced = [f["id"] for f in feats if not f["grid"] or not cell(f["grid"][0]["ar"], f["site"])]
print(len(points), "points,", len(squares), "squares; unplaced:", unplaced)
xs = [p["geometry"]["coordinates"] for p in points]
print("bbox", min(x for x, _ in xs), min(y for _, y in xs), max(x for x, _ in xs), max(y for _, y in xs))
