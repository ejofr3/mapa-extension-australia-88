# Remote & Very Remote Australia — WHV 462 Eligible Postcodes Map

Interactive map highlighting Australian postcodes eligible for the second/third
Work & Holiday Visa (subclass 462) Tourism & Hospitality work concession
(eligible specified work from 22 June 2021).

## Run

`fetch()` needs a real web server (file:// won't work):

```sh
python3 -m http.server 8000
# then open http://localhost:8000
```

## Files

- `index.html` — Leaflet map with toggleable zone layers, legend, popups
- `postcodes-data.js` — source-of-truth postcode definitions for all 5 zones
- `postcodes.geojson` — 2,291 postcode polygons, each tagged with its zone memberships
- `postcodes-fallback.json` — 223 postcodes with no ABS polygon (mostly PO-box-only). Not drawn on the map; findable through search.
- `towns.json` — postcode → state, town/suburb names, approximate centre. Used for popups and the search box.
  Rebuild with `scripts/build-towns.py` (instructions at the top of the script).

## Data sources

- Polygons: ABS POA boundaries (via `ferocia/australia-geojsons`, Visvalingam-simplified)
- Town names and centroids: `matthewproctor/australianpostcodes`
- Postcode lists: Australian Dept of Home Affairs WHV 462 specified work page
- Tiles: OpenStreetMap
