#!/usr/bin/env python3
"""Build towns.json: postcode -> {state, towns, approx centre} for the popup + search.

Usage:
  curl -L -o australian_postcodes.csv \
    https://raw.githubusercontent.com/matthewproctor/australianpostcodes/master/australian_postcodes.csv
  python3 scripts/build-towns.py australian_postcodes.csv > towns.json

Output: {"2481": {"s": "NSW", "t": ["Broken Head", "Byron Bay", ...], "c": [lat, lng], "po": 0}, ...}
  po = 1 when the postcode is PO-box / large-volume-receiver only (no real area).
"""
import csv, json, re, sys

SKIP = re.compile(r"(\bDC\b|\bGPO\b|\bMC\b|\bLPO\b|\bPO\b|POST OFFICE|\bBC\b|DELIVERY CENTRE|MAIL CENTRE)")
SMALL = {"of", "and", "the", "on", "upon"}

def title(name):
    words = re.split(r"(\s+|-)", name.lower())
    out = []
    for i, w in enumerate(words):
        if not w.strip() or w == "-":
            out.append(w); continue
        if i and w in SMALL:
            out.append(w); continue
        w = w[0].upper() + w[1:]
        if w.startswith("Mc") and len(w) > 2: w = "Mc" + w[2].upper() + w[3:]
        if w.startswith("O'") and len(w) > 2: w = "O'" + w[2].upper() + w[3:]
        out.append(w)
    return "".join(out)

rows = [r for r in csv.DictReader(open(sys.argv[1], newline="", encoding="utf-8"))
        if not r["status"].startswith("Removed") and re.fullmatch(r"\d{4}", r["postcode"])]
pcs = {}
for r in rows:
    d = pcs.setdefault(r["postcode"], {"states": {}, "names": {}, "pts": [], "types": set()})
    d["states"][r["state"]] = d["states"].get(r["state"], 0) + 1
    d["types"].add(r["type"])
    try:
        lat, lng = float(r["lat"]), float(r["long"])
        if lat and lng: d["pts"].append((lat, lng))
    except ValueError:
        pass
    nm = r["locality"].strip()
    if nm: d["names"].setdefault(nm.upper().replace("-", " "), (nm, r["type"]))

# Known-bad coordinates in the source CSV.
FIX_CENTRE = {"2899": [-29.0408, 167.9547]}  # Norfolk Island (source puts it near Albury)
# Rough state bounding boxes: (lat_min, lat_max, lng_min, lng_max). A centre outside
# its own state is a source error; drop it rather than send people to the wrong place.
BOX = {"NSW": (-37.6, -28.1, 140.9, 153.7), "ACT": (-36, -35.1, 148.7, 149.5),
       "VIC": (-39.3, -33.9, 140.9, 150.1), "QLD": (-29.3, -9, 137.9, 153.6),
       "SA": (-38.1, -25.9, 129, 141.1), "WA": (-35.2, -13.6, 112.9, 129.1),
       "TAS": (-43.7, -39.5, 143.8, 148.5), "NT": (-26.1, -10.9, 128.9, 138.1)}

out = {}
for pc in sorted(pcs):
    d = pcs[pc]
    names = [nm for nm, _ in d["names"].values()]
    keep = [n for n in names if not SKIP.search(n.upper())] or names
    towns = sorted({title(n) for n in keep})
    pts = d["pts"]
    c = [round(sum(p[0] for p in pts) / len(pts), 4), round(sum(p[1] for p in pts) / len(pts), 4)] if pts else None
    st = max(d["states"], key=d["states"].get)
    if pc in FIX_CENTRE:
        c = FIX_CENTRE[pc]
    elif c and st in BOX:
        a, b, lo, hi = BOX[st]
        if not (a <= c[0] <= b and lo <= c[1] <= hi):
            c = None
    out[pc] = {"s": st, "t": towns, "c": c,
               "po": int("Delivery Area" not in d["types"])}
json.dump(out, sys.stdout, separators=(",", ":"), ensure_ascii=False)
