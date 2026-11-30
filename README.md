# Domasław 10/11/12 and Chrzanów 4 — a Bronze Age cemetery, as an open archive

The Lusatian Urnfield cemetery at **Domasław 10/11/12** and **Chrzanów 4** (gm. Kobierzyce, pow. wrocławski, Poland),
in use from ca. 1300/1250 to 400 BC and excavated in 2006–2008 ahead of the Wrocław Motorway Bypass, republished from
its source catalogue as a static, open repository:

- an interactive **GeoContext** map: <https://geocontext.info/geocontext-front/openhistorymap/domaslaw/map>
- a scroll-driven **Storybook** narration (`story.json`): <https://geocontext.info/geocontext-storybook/openhistorymap/domaslaw/>
- an **OntoRAG** knowledge-graph dataset over the catalogue text (`manifest.json`, `content/`, `ontology/`), explorable on
  <https://hub.ontorag.org/#/explore/openhistorymap/domaslaw>.

## Source and licence

Everything here is derived from:

> Zarzycka-Anioła A., Anioła M., Dolata-Daszkiewicz I., Józefowska A., Nowaczyk K., Nowaczyk L. (2022).
> *Cmentarzysko z epoki brązu w Domasławiu 10/11/12 i Chrzanowie 4, pow. wrocławski*, Tom I – Katalog, Tom II – Tablice:
> Domasław stan. 10/11/12, Tom III – Tablice: Chrzanów stan. 4. Wrocław: Instytut Archeologii i Etnologii PAN.
> DOI [10.23858/Wr/k/009](https://doi.org/10.23858/Wr/k/009). Digital edition: [RCIN](https://rcin.org.pl/dlibra/publication/273285/edition/237041/content).

published under **Creative Commons Attribution-ShareAlike 3.0 Poland** (CC BY-SA 3.0 PL). This repository is released
under the same licence; see `LICENSE`. The source PDFs are not redistributed here: download them from RCIN.

## What is in the repository

| Path | What |
|---|---|
| `data/features.json`, `data/features.csv` | The 1,548 catalogue entries, parsed from the text of Tom I: number, site, grid square, plates, type, rite, depth, size, inventory, anthropology, chronology, ¹⁴C, description (verbatim, Polish). |
| `obiekty/<id>.html` | One card per feature, shown in the map's detail panel. |
| `tablice/<n>.jpg` | The 999 plates of Tom II–III (plans, sections, grave goods), 80 dpi greyscale. |
| `datasets/*.geojson` | **Schematic** map layers (see below). |
| `gcx.json`, `story.json` | GeoContext map and Storybook narration. |
| `datapackage.json` | Frictionless Data Package descriptor. |
| `manifest.json`, `content/`, `ontology/` | OntoRAG dataset. `content/sources/` holds the catalogue text, one section per entry. |
| `scripts/` | The deterministic scripts that build all of the above from the PDFs. |

## The map is schematic

The three volumes contain **no georeferenced plan**: the authors announce the general plan of the cemetery for a later
volume. Each feature is located only by its 10 × 10 m excavation-grid square (*ar*) and quarter. The map therefore places
features on a **schematic grid**: Domasław rows 25–37 × columns ad–au; Chrzanów sections B–F, squares 1–100 in rows of
ten, each section drawn as its own block. Blocks are anchored near the two villages, north-up. Relative positions inside
a block follow the catalogue; absolute position, orientation and the arrangement of blocks are **not surveyed**, and
quarters are not used. Every feature carries `schematic: true`. When the authors publish the general plan, only
`scripts/build_geo.py` needs to change.

## The knowledge graph (OntoRAG)

`ontology/world.ttl` is a first, **unreviewed** extraction over all 1,551 chunks of the catalogue (one chunk per entry,
plus the introduction): 20,960 entities, among them 5,833 vessels, 667 graves and 509 urns, each fact linked to the
catalogue passage it was read from. The model was `google/gemini-2.5-flash-lite` via OpenRouter, run on 30 November 2026.

- The schema was induced from the text and aligned to the [Open History Map ontology](https://w3id.org/ohm)
  (`ontology/alignment.json`). The proposed card was reduced to the OHM terms plus terms proposed independently in at
  least 10 chunks (`schema_card.proposed.json`; the full proposal is `schema_card.proposed.full.json`). **No person has
  approved it yet**: there is no `ontology/schema_card.json`.
- Expect duplicates a review would merge: the same kind of feature appears as `Grave`, `BurialPit` or
  `ArchaeologicalFeature`, and chronology is split across period, phase and culture classes.
- 29 chunks produced no schema proposal (`ontology/skipped_chunks.json`); every chunk has instances.
- The per-chunk model output is kept in `ontology/instances.raw.jsonl` and `ontology/proposals.raw.jsonl`, so the graph
  can be rebuilt after a card review without paying for the chunks again.

The graph adds nothing the catalogue does not say: it is the catalogue, made queryable. For citation and interpretation,
go back to the printed entry it points to.

## Rebuilding

```bash
pdftotext -layout sources/<Tom I>.pdf /tmp/t1.txt
python3 scripts/parse_catalogue.py /tmp/t1.txt data
python3 scripts/build_geo.py .
python3 scripts/render_plates.py . <dir with plates_t2.json, plates_t3.json>
```

---

*PL — Cmentarzysko ludności łużyckiej kultury pól popielnicowych w Domasławiu 10/11/12 i Chrzanowie 4, opublikowane
ponownie jako otwarte archiwum: mapa GeoContext (plan schematyczny według siatki arowej), narracja Storybook i zbiór
danych OntoRAG. Źródło: Zarzycka-Anioła et al. 2022, DOI 10.23858/Wr/k/009, licencja CC BY-SA 3.0 PL.*
