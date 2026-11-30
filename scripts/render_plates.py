"""Render each plate (tablica) of Tom II and III to tablice/<n>.jpg (greyscale, 80 dpi)."""
import json, subprocess, sys
from pathlib import Path
root, work = Path(sys.argv[1]), Path(sys.argv[2])
vols = {2: next((root / "sources").glob("*T2*.pdf")), 3: next((root / "sources").glob("*T3*.pdf"))}
out = root / "tablice"; out.mkdir(exist_ok=True)
index = {}
for v, pdf in vols.items():
    found = {int(k): p for k, p in json.loads((work / f"plates_t{v}.json").read_text()).items()}
    lo, hi = min(found), max(found)
    for n in range(lo, hi + 1):            # a caption the text layer missed: next page after n-1
        if n not in found and (n - 1) in found:
            found[n] = found[n - 1] + 1
    for n, page in sorted(found.items()):
        dst = out / f"{n}.jpg"
        index[n] = {"tom": v, "page": page}
        if dst.exists(): continue
        subprocess.run(["pdftoppm", "-jpeg", "-jpegopt", "quality=70", "-gray", "-r", "80",
                        "-f", str(page), "-l", str(page), "-singlefile", str(pdf), str(out / str(n))], check=True)
(root / "data/plates.json").write_text(json.dumps(index, indent=0))
print(len(index), "plates")
