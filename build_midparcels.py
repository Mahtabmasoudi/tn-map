#!/usr/bin/env python3
# =====================================================================
# build_midparcels.py  —  make the "Midsize · Assessment" dataset
# ---------------------------------------------------------------------
# Extracts the 250–500 ac slice of your TN county-assessment parcels
# (the SAME source tn_bigparcels.js came from, just the smaller band)
# and writes tn_midparcels.js, which the map loads for the
# "Midsize · Assessment" analysis (#4).
#
# INPUT: a parcel file you already have — whatever tn_bigparcels.js was
#        built from. Supported: GeoJSON (.geojson/.json) or CSV/TSV.
#        Point INPUT_FILE at it below, then run:  python build_midparcels.py
#
# It auto-detects the common assessment column names (owner, county,
# acreage, land value, appraised, assessed, land use, GIS link). If your
# file uses different names, add them to the CANDIDATES lists below.
# Only Python's standard library is used.
# =====================================================================
import csv, json, math, sys, urllib.request, urllib.parse
from pathlib import Path

# ------------------------- CONFIG (edit these) -----------------------
INPUT_FILE = "parcels.geojson"   # <-- your parcel data (GeoJSON or CSV) that built tn_bigparcels.js
AC_MIN     = 250                 # midsize band: keep 250 <= acres < 500
AC_MAX     = 500
TAG_HUC    = True                # tag each parcel with its HUC8 watershed (needs internet); False to skip
# ---------------------------------------------------------------------

HERE   = Path(__file__).resolve().parent
OUT_JS = HERE / "tn_midparcels.js"
HUC_URL = ("https://services.arcgis.com/P3ePLMYs2RVChkJx/arcgis/rest/services/"
           "Watershed_Boundary_Dataset_HUC_8s/FeatureServer/0/query")

# Column-name candidates (case-insensitive). Add yours if auto-detect misses.
CAND = {
 "ac":   ["CALCAC","DEEDAC","ACRES","GISACRES","ACREAGE","ACRE","LEGALACRE","CALC_ACRE","DEED_ACRE","GIS_ACRES","SHAPE_AREA_AC"],
 "co":   ["COUNTY","CO","COUNTYNAME","CNTY","COUNTY_NAM","COUNTY_NAME","CO_NAME"],
 "own":  ["OWNER","OWNER1","OWNERNAME","OWN","OWNER_NAME","NAME","OWNERNME"],
 "land": ["LANDMKT","LANDVALUE","LAND_VAL","LANDVAL","MKTLAND","LANDMARKET","LNDVALUE","LAND_MKT","MKT_LAND","LANDMARKETVALUE","LANDMARKETVAL"],
 "appr": ["APPRAISAL","APPRAISED","APPR","TOTALAPPR","TOTAL_APPR","TOTALVALUE","TOTALVAL","APPRTOTAL","TOTAPPR","APPRVALUE","TOTAL_APPRAISED"],
 "assd": ["ASSESSMENT","ASSESSED","ASSDVALUE","ASSESS","ASSD","ASSESSEDVALUE","ASSD_VALUE"],
 "imp":  ["IMPRVALUE","IMPROVEMENT","IMPRMKT","IMPVALUE","IMPR","BLDGVALUE","IMPRVMENT","IMPMKT"],
 "lu":   ["LANDUSE","LAND_USE","LU","USE","PROPCLASS","PROPERTYUSE","CLASS","PROP_USE","LUDESC"],
 "gis":  ["GISLINK","GIS_LINK","GISID","GIS","PARCELID","PARCEL_ID","PARID","PIN","APN"],
 "lat":  ["LAT","LATITUDE","Y","POINT_Y","CENTROID_Y","INTPTLAT"],
 "lon":  ["LON","LONG","LONGITUDE","X","POINT_X","CENTROID_X","INTPTLON"],
}

def pick(keys, want):
    low = {k.lower(): k for k in keys}
    for c in CAND[want]:
        if c.lower() in low:
            return low[c.lower()]
    return None

def num(v):
    if v is None: return None
    try:
        f = float(str(v).replace(",", "").replace("$", "").strip())
        return f
    except (TypeError, ValueError):
        return None

# ------------------------- geometry helpers --------------------------
def centroid(geom):
    """Rough centroid (mean of the exterior-ring vertices) for a GeoJSON geometry."""
    if not geom: return None
    t, c = geom.get("type"), geom.get("coordinates")
    if not c: return None
    pts = []
    if t == "Point": pts = [c]
    elif t == "Polygon": pts = c[0]
    elif t == "MultiPolygon": pts = c[0][0]
    elif t == "LineString": pts = c
    if not pts: return None
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (sum(ys)/len(ys), sum(xs)/len(xs))   # (lat, lon)

# ------------------------- HUC8 point-in-polygon ---------------------
def fetch_huc_polygons():
    tn = {"xmin":-90.6,"ymin":34.8,"xmax":-81.4,"ymax":36.9,"spatialReference":{"wkid":4326}}
    params = {"where":"1=1","geometry":json.dumps(tn),"geometryType":"esriGeometryEnvelope",
              "inSR":"4326","spatialRel":"esriSpatialRelIntersects","outFields":"huc8,name",
              "returnGeometry":"true","outSR":"4326","resultRecordCount":"1000","f":"geojson"}
    q = HUC_URL + "?" + urllib.parse.urlencode(params)
    try:
        req = urllib.request.Request(q, headers={"User-Agent":"Mozilla/5.0","Accept":"application/json"})
        with urllib.request.urlopen(req, timeout=45) as r:
            gj = json.loads(r.read().decode("utf-8","replace"))
    except Exception as e:
        print(f"  (HUC fetch failed: {e}; parcels will have no watershed code)")
        return []
    polys = []
    for f in gj.get("features", []):
        p = f.get("properties") or {}
        huc = str(p.get("huc8") or p.get("HUC8") or "")
        g = f.get("geometry") or {}; t, co = g.get("type"), g.get("coordinates")
        if not huc or not co: continue
        if t == "Polygon": polys.append((huc,[co]))
        elif t == "MultiPolygon": polys.append((huc,co))
    return polys

def _in_ring(lon, lat, ring):
    inside=False; n=len(ring); j=n-1
    for i in range(n):
        xi,yi=ring[i][0],ring[i][1]; xj,yj=ring[j][0],ring[j][1]
        if ((yi>lat)!=(yj>lat)) and (lon < (xj-xi)*(lat-yi)/((yj-yi) or 1e-12)+xi): inside=not inside
        j=i
    return inside

def huc_for(lon, lat, polys):
    for huc, mp in polys:
        for poly in mp:
            if poly and _in_ring(lon, lat, poly[0]) and not any(_in_ring(lon,lat,h) for h in poly[1:]):
                return huc
    return ""

# ------------------------- read parcels ------------------------------
def rows_from_input(path):
    """Yield (props, geom_or_None) for each parcel."""
    ext = path.suffix.lower()
    if ext in (".geojson", ".json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        feats = data.get("features", data if isinstance(data, list) else [])
        for f in feats:
            yield (f.get("properties") or {}), f.get("geometry")
    elif ext in (".csv", ".tsv"):
        delim = "\t" if ext == ".tsv" else ","
        with open(path, newline="", encoding="utf-8-sig") as fh:
            for row in csv.DictReader(fh, delimiter=delim):
                yield row, None
    else:
        raise SystemExit(f"Unsupported input type: {ext}. Use GeoJSON or CSV.")

# ------------------------- main --------------------------------------
def main():
    path = (HERE / INPUT_FILE) if not Path(INPUT_FILE).is_absolute() else Path(INPUT_FILE)
    if not path.exists():
        raise SystemExit(f"Input parcel file not found: {path}\n"
                         f"Set INPUT_FILE at the top of this script to your parcel data "
                         f"(the GeoJSON/CSV that tn_bigparcels.js was built from).")

    # detect columns from the first row
    first_props = None
    for props, _ in rows_from_input(path):
        first_props = props; break
    if not first_props:
        raise SystemExit("Input file has no parcels.")
    cols = {k: pick(first_props.keys(), k) for k in CAND}
    print("Detected columns:")
    for k in ("ac","co","own","land","appr","assd","lu","gis","lat","lon"):
        print(f"  {k:5s}-> {cols[k]}")
    if not cols["ac"]:
        raise SystemExit("Could not find an ACREAGE column. Add its name to CAND['ac'].")
    if not (cols["land"] or cols["appr"]):
        raise SystemExit("Could not find a LAND VALUE or APPRAISED column. Add it to CAND['land'] or CAND['appr'].")

    huc_polys = fetch_huc_polygons() if TAG_HUC else []
    if TAG_HUC: print(f"HUC8 polygons: {len(huc_polys)}")

    out, seen, skipped = [], set(), 0
    for props, geom in rows_from_input(path):
        ac = num(props.get(cols["ac"]))
        if ac is None or not (AC_MIN <= ac < AC_MAX):
            continue
        land = num(props.get(cols["land"])) if cols["land"] else None
        appr = num(props.get(cols["appr"])) if cols["appr"] else None
        assd = num(props.get(cols["assd"])) if cols["assd"] else None
        imp  = num(props.get(cols["imp"]))  if cols["imp"]  else None
        val  = land if (land and land > 0) else appr        # prefer land-only value
        if not val or val <= 0:
            skipped += 1; continue
        # centroid: geometry, else lat/lon columns
        latlon = centroid(geom)
        if latlon is None and cols["lat"] and cols["lon"]:
            la, lo = num(props.get(cols["lat"])), num(props.get(cols["lon"]))
            latlon = (la, lo) if (la is not None and lo is not None) else None
        if latlon is None:
            skipped += 1; continue
        lat, lon = round(latlon[0], 6), round(latlon[1], 6)
        gis = str(props.get(cols["gis"]) or "").strip()
        key = gis or f"{lat},{lon},{round(ac)}"
        if key in seen: continue
        seen.add(key)
        out.append({"lat":lat, "lon":lon, "ac":int(round(ac)),
                    "own":str(props.get(cols["own"]) or "").strip(),
                    "co":str(props.get(cols["co"]) or "").strip(),
                    "huc":huc_for(lon, lat, huc_polys) if huc_polys else "",
                    "lmk":int(round(land)) if (land and land>0) else int(round(val)),
                    "imp":int(round(imp)) if (imp and imp>0) else 0,
                    "appr":int(round(appr)) if (appr and appr>0) else 0,
                    "assd":int(round(assd)) if (assd and assd>0) else 0,
                    "lu":str(props.get(cols["lu"]) or "").strip(),
                    "perAc":int(round(val/ac))})

    if not out:
        raise SystemExit("No 250–500 ac parcels with a value were found. Check the acreage/value columns.")

    out.sort(key=lambda p: (p["co"], -p["ac"]))
    body = ",\n".join(json.dumps(p, separators=(",",":"), ensure_ascii=False) for p in out)
    header = ("/* tn_midparcels.js — 250–500 ac county-assessment parcels for the\n"
              "   \"Midsize · Assessment\" analysis. AUTO-GENERATED by build_midparcels.py\n"
              "   from your parcel data. LANDVALMIDA[i] = {lat,lon,ac,own,co,huc,lmk,imp,appr,assd,lu,perAc}. */\n")
    OUT_JS.write_text(header + "const LANDVALMIDA=[\n" + body + "\n];\n", encoding="utf-8")

    nCo = len({p["co"] for p in out}); nHuc = len({p["huc"] for p in out if p["huc"]})
    print(f"\nWrote {OUT_JS.name}: {len(out)} parcels across {nCo} counties / {nHuc} watersheds "
          f"({skipped} skipped for missing value/centroid).")
    print("Reload land_values.html and open 'Midsize · Assessment'.")

if __name__ == "__main__":
    main()
