# Land Values — ATTOM assessor market land value (interactive map)

Standalone interactive Leaflet map of the **assessor's market land value per acre**
for Tennessee's large rural parcels (**500–1,200 acres**), 2016–2025, sourced from
the **ATTOM Property API**. County / Watershed choropleth, clickable year tabs, a
10-year overall view, a 2026 county-assessment snapshot, and statewide trend +
sale-price charts.

The map's **Reference Layers** panel has three toggles, all **off at load** (the map
opens as the choropleth); tick one to reveal it:

- **All property** — every parcel shape, clickable for owner / acreage / assessment.
- **Large property** — **every 500+ ac parcel as a clickable dot at any zoom** (so you
  can see and click them from far out), plus the large-band ATTOM value points and, at
  z12+, the detailed parcel shapes.
- **Midsize property** — the 250–500 ac parcel shapes (z12+) **plus** the midsize-band
  ATTOM value points (which show at any zoom, once the pipeline has fetched them).

Everything is **clickable** — a point for its ATTOM value + 10-yr sparkline, a far-out
dot or a shape for its assessment record (mid-size shapes also show the ATTOM 10-yr
trend where one matches).

**About zoom.** The parcel **shapes** are pre-baked tiles that only exist at **zoom
12–14** — nothing is stored below z12, so the shapes physically can't be drawn further
out (rendering z12 tiles across a z8 view would need thousands of tiles). To see
parcels from far away, the **Large property** layer shows lightweight centroid **dots**
instead — clickable at any zoom — and hands off to the shapes once you pass z12.
Clicking shapes now works from **z12** (was z13). The **All property** and **Midsize**
layers have no far-out dot set, so their shapes still start at z12; a midsize/all-parcel
dot overview would need a generated centroid file.

The **Land Value Summary** card has **four analysis buttons** in its header — one per
combination of parcel size and data source. The chosen one drives the whole by-county
analysis (the choropleth fill, the stat tiles, and the ranked table):

1. **Large · ATTOM 10-yr** — 500–1,200 ac, ATTOM (`LANDVAL`); uses the year tabs for the year.
2. **Large · Assessment** — 500–1,200 ac, 2026 TN county assessment (`BIGPARCELS`).
3. **Midsize · ATTOM 10-yr** — 250–500 ac, ATTOM (`LANDVALMID`); fills in once `run_update.cmd` fetches the midsize band.
4. **Midsize · Assessment** — 250–500 ac, county assessment. Populated by running
   **`build_midparcels.py`** against your parcel data (see below) to generate
   `tn_midparcels.js`. Until then it shows a "no data yet" note.

### Building "Midsize · Assessment" (`build_midparcels.py`)

The large-band assessment (`tn_bigparcels.js`) was built already filtered to 500+ ac, so
there's no 250–500 ac slice to rank yet. `build_midparcels.py` makes it from the **same
source** — your parcel data with assessment attributes (the file `tn_bigparcels.js` came
from). Point `INPUT_FILE` at that parcel file (a **GeoJSON** or **CSV** with owner,
county, acreage, land/appraised value, land use, GIS link) and run:

```
python build_midparcels.py
```

It auto-detects the common assessment column names, keeps the `250 ≤ acres < 500` band,
tags each parcel with its HUC8 watershed, and writes **`tn_midparcels.js`**. Reload the
page and open **Midsize · Assessment** — it fills in with the same wide county coverage
the large band has. (If your columns use unusual names, add them to the `CAND` lists at
the top of the script.) The map loads `tn_midparcels.js` only if it exists, so nothing
breaks before you generate it.

The **ATTOM** analyses read the **year tabs** (2016–2025 / 10-Year Overall) for the
year; the **Assessment** analyses are the 2026 snapshot, so the year tabs gray out
while one is selected. ("2026 Assessment" used to be a year tab — it's now folded into
these buttons.)

Open `land_values.html` (or the folder root — `index.html` redirects to it). The
parcel and watershed layers need internet; county boundaries are embedded and work
offline.

## What's in this folder

| File | What it does |
|---|---|
| `land_values.html` | The map page. |
| `index.html` | Redirect to `land_values.html`. |
| `tn_landvals_data.js` | The dataset the map reads. **Regenerated** by the updater. |
| `tn_shared.js`, `tn_shared.css` | Shared map engine + styles. |
| `tn_bigparcels.js` | Large-parcel (500+ ac) overview dots + assessment values. |
| `tn_boundaries.js` | County boundaries (embedded). |
| `land_values_update.py` | The ATTOM refresh pipeline (you don't edit this to use it). |
| `build_midparcels.py` | One-off: builds `tn_midparcels.js` (250–500 ac assessment) for "Midsize · Assessment". |
| `setup.cmd` | Run **once** to check Python and create your key file. |
| `run_update.cmd` | **Double-click to refresh** from ATTOM + push to GitHub. |
| `attom_api_key.txt` | **Your ATTOM API key** (one line). Never committed. |
| `attom_cache.json` | The updater's memory of each parcel's history (saves API calls). |
| `needs_review.txt` | Written each run — parcels ATTOM had no value history for. |
| `update_log.txt` | Written each run — what it did. |

## First-time setup (once)

1. If you don't have Python: install it from <https://www.python.org/downloads/> and
   **tick "Add python.exe to PATH"** during install.
2. Double-click **`setup.cmd`**. It checks Python and creates `attom_api_key.txt`.
   (Nothing to install — the pipeline uses only Python's standard library.)
3. Open **`attom_api_key.txt`** in Notepad and paste your ATTOM API key on the first
   line (replacing the `PASTE-...` placeholder). Get a key from your ATTOM Cloud
   account at <https://api.developer.attomdata.com/>. You can instead set an
   `ATTOM_API_KEY` environment variable.
4. **Git (only needed for auto-push).** If you want `run_update.cmd` to push to
   GitHub, this folder has to be a git repo with a remote. Either drop these files
   into an existing repo, or set one up once:

   ```powershell
   cd C:\Users\mahta\Downloads\land_values
   git init
   git add . && git commit -m "Land values (ATTOM) standalone"
   git branch -M main
   git remote add origin <your-repo-url>
   git push -u origin main
   ```

   Windows already has your GitHub credential saved from earlier HTTPS pushes, so it
   won't prompt. Don't want auto-push? Set `AUTO_GIT_PUSH = False` at the top of
   `land_values_update.py` and skip this step.

## Everyday use

Double-click **`run_update.cmd`**. It will:

- pull every parcel **250–1,200 ac** in all 95 TN counties from ATTOM's
  `property/snapshot` (one sweep, then split into the two bands),
- read each parcel's **market land value** history from `assessmenthistory/detail`
  and build its per-year value-per-acre series,
- tag each parcel with its HUC8 watershed (live TN watershed service),
- split into the **large** band (500–1,200 ac) and the **mid-size** band
  (250–500 ac), and regenerate the **`LANDVAL`** / **`LANDVALYR`** and
  **`LANDVALMID`** / **`LANDVALYRMID`** blocks of `tn_landvals_data.js`,
- and `git commit` + `git push` the change.

When it finishes, glance at **`update_log.txt`** (e.g. "LARGE 421 / MID 260
parcels") and **`needs_review.txt`** (parcels ATTOM had no value for).

### The size layers and their ATTOM points

Both size layers pair parcel **shapes** with that band's ATTOM **value points**:

- **Large property** shows the large-band ATTOM value points (`LANDVAL`, 500–1,200 ac)
  as green dots colored by 10-yr change, plus the 500+ ac parcel shapes at z12+.
- **Midsize property** shows the midsize-band value points (`LANDVALMID`, 250–500 ac)
  plus the 250–500 ac parcel shapes at z12+ (teal).

The green value points show at any zoom and are populated by the ATTOM pipeline (empty
until `run_update.cmd` has run). The parcel shapes come from the property-parcel tiles,
styled to **only** their band (`≥500` for large, `250 ≤ acres < 500` for midsize) and
work immediately. Clicking a **point** gives its ATTOM value + 10-yr sparkline; clicking
a **shape** gives the assessment record (a midsize shape also appends the ATTOM 10-yr
trend where a mid-band record matches it). The bands never overlap. To change them, edit
`AC_MIN` / `AC_MAX` / `MID_AC_MIN` at the top of `land_values_update.py`.

### What it regenerates vs. preserves

The updater rewrites only the **ATTOM-sourced** blocks:

- `LANDVAL` — large-band (500–1,200 ac) per-parcel value series
- `LANDVALYR` — large-band statewide yearly median rollup
- `LANDVALMID` — mid-band (250–500 ac) per-parcel value series
- `LANDVALYRMID` — mid-band statewide yearly median rollup

It **preserves verbatim** the two blocks that are *not* from ATTOM:

- `WPARCELS` — target-watershed parcel geometry (assessment + shapes)
- `LANDPX` — large-parcel **sale-price** trend (TN Comptroller sales)

So a refresh never touches your sale-price chart or the target-watershed overlay.

## The ATTOM calls (what "standalone API key calls" means here)

All ATTOM access lives in `land_values_update.py` and is authenticated with **your
own API key**, read from `attom_api_key.txt` (or the `ATTOM_API_KEY` env var) — the
key is **never hard-coded** and is git-ignored. Endpoints used:

- `GET propertyapi/v1.0.0/property/snapshot` — large parcels per county
  (`geoid=CO<fips>`, lot-size band filter).
- `GET propertyapi/v1.0.0/assessmenthistory/detail` — per-year market land value
  for each parcel (`attomid=<id>`).

Base URL `https://api.gateway.attomdata.com/propertyapi/v1.0.0`; the key goes in the
`apikey` request header.

> **Note on the lot-size filter.** The county search sends ATTOM's lot-size range
> filter (`lotsize1` = min acres, `lotsize2` = max acres). If your ATTOM plan names
> those parameters differently, change `LOT_MIN_PARAM` / `LOT_MAX_PARAM` at the top
> of `land_values_update.py` — the script always re-filters client-side to the
> 500–1,200 ac band, so it can't be corrupted by a wrong server-side filter.

## Your ATTOM daily call limit (and how the run survives it)

ATTOM plans cap how many calls you can make per day; **the quota resets at 23:59:59
PDT (= 02:59:59 America/New_York)**. A first full statewide sweep is call-heavy —
roughly one search call per county plus **one history call per parcel**, so 600–1,500+
calls — which can exhaust a small daily plan before it finishes.

The pipeline is built for exactly this:

- It **caches progress after every county** (`attom_cache.json`), so calls you've
  already spent are never lost, even if the run stops partway.
- When ATTOM refuses a call (401/403 = quota used up) **or** you hit the optional
  `CALL_BUDGET`, it **stops gracefully** — writes the map from whatever it has so far,
  saves the cache, and tells you it's not finished.
- The **next run skips every county already cached** and picks up exactly where it
  left off, spending calls only on new work.

So to build the dataset under a tight daily cap: set `CALL_BUDGET` a little below your
daily allowance, and just re-run `run_update.cmd` once a day (after ~3 a.m. ET) until
the log says `counties complete: 95/95`. The map fills in a bit more each day.

### Make it refresh automatically (Windows Task Scheduler)

**While first building it out** under a daily cap, run it every morning just after the
reset:

```powershell
schtasks /create /tn "Land values update" /tr "\"C:\Users\mahta\Downloads\land_values\run_update.cmd\"" /sc daily /st 03:05
```

**Once it's complete** (95/95), appraisals change slowly, so switch to monthly:

```powershell
schtasks /create /tn "Land values update" /tr "\"C:\Users\mahta\Downloads\land_values\run_update.cmd\"" /sc monthly /d 1 /st 08:00
```

To remove it later: `schtasks /delete /tn "Land values update" /f`

## Settings you can change

Open `land_values_update.py` — the top has a small **CONFIG** block:

- `AC_MIN = 500`, `AC_MAX = 1200`, `MID_AC_MIN = 250` — the two parcel bands.
- `AUTO_GIT_PUSH = True` — set `False` to update files but not push to GitHub.
- `CACHE_DAYS = 30` — reuse each parcel's ATTOM history for this many days (saves calls).
- `ONE_COUNTY = ""` — set to a FIPS like `"47037"` (Davidson) to test one county first.
- `CALL_BUDGET = 0` — max ATTOM calls per run before stopping gracefully (`0` = no cap).
  Set it below your daily allowance so a run never blows the whole quota; progress is
  cached and the next run resumes.

## If something goes wrong

- **"No ATTOM API key found"** — paste your key into `attom_api_key.txt` (first line).
- **"STOPPED early: ATTOM refused the call (401/403)"** — either the key is wrong, or
  (more often) your **daily quota is used up**. The run saves its progress and exits
  cleanly; re-run after the reset (~3 a.m. ET) and it resumes from cache.
- **"No parcels gathered yet … left unchanged"** — the script refuses to blank your
  data file when it couldn't gather anything; check the key, coverage, and lot-size
  params, then re-run after the quota resets.
- **Push failed** — files are still updated locally; run `git push` yourself, or set
  `AUTO_GIT_PUSH = False`.
