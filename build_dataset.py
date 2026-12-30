#!/usr/bin/env python3
"""Build the open county code citation index from Third Harvest Explorer county records.
Usage: python3 build_dataset.py /path/to/report-counter-wt/data/critical-areas/counties
Only copies fields that exist in the verified records; nothing is inferred."""
import csv, json, sys, glob, os, subprocess, datetime

SRC = sys.argv[1]
OUT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://thirdharvest.farm"
STATES = {"wa": "Washington", "or": "Oregon", "ca": "California", "id": "Idaho", "mt": "Montana", "ut": "Utah", "wy": "Wyoming", "az": "Arizona", "nv": "Nevada", "hi": "Hawaii", "ak": "Alaska", "nm": "New Mexico", "de": "Delaware", "ri": "Rhode Island", "ct": "Connecticut", "nh": "New Hampshire", "vt": "Vermont", "ma": "Massachusetts", "co": "Colorado", "nd": "North Dakota", "me": "Maine", "nj": "New Jersey", "md": "Maryland", "sd": "South Dakota", "ny": "New York", "wi": "Wisconsin", "fl": "Florida", "wv": "West Virginia", "pa": "Pennsylvania", "ar": "Arkansas", "mn": "Minnesota", "sc": "South Carolina", "la": "Louisiana", "al": "Alabama", "ok": "Oklahoma", "ms": "Mississippi", "oh": "Ohio", "in": "Indiana", "ne": "Nebraska", "nc": "North Carolina", "va": "Virginia", "tx": "Texas", "ia": "Iowa", "ks": "Kansas", "tn": "Tennessee", "il": "Illinois", "ky": "Kentucky"}

def primary_source(r):
    src = r["sources"]
    pool = [s for s in src if not s["label"].startswith("RCW") and s["kind"] != "report"] or src
    pref = [s for s in pool if "critical areas" in s["label"].lower() or "buffer" in s["label"].lower() or "riparian" in s["label"].lower()]
    pref = pref or [s for s in pool if s["kind"] == "code"] or pool
    return pref

def ab(u):
    return u if u.startswith("http") else SITE + u

records = []
for st in STATES:
    for f in sorted(glob.glob(os.path.join(SRC, st, "*.json"))):
        d = json.load(open(f))
        if not d.get("liveReporting"):
            continue
        rec = {
            "state": d["state"],
            "state_name": d["stateName"],
            "county": d["countyName"],
            "fips": d["fips"],
            "fish_or_perennial_buffer": d.get("typeFBufferFt"),
            "nonfish_or_intermittent_buffer": d.get("typeNBufferFt"),
            "buffer_units": "feet unless the value says otherwise",
            "code_basis": d.get("codeBasis"),
            "buffer_details": d.get("bufferDetails", []),
            "update_in_progress": d.get("updateInProgress"),
            "periodic_update_deadline": d.get("periodicUpdateDeadline"),
            "cao_last_updated": d.get("caoLastUpdated"),
            "summary": d.get("oneLineSummary"),
            "last_reviewed": d.get("lastReviewed"),
            "code_read": d.get("codeRead"),
            "sources": [{"label": s["label"], "url": ab(s["url"]), "kind": s.get("kind")} for s in d.get("sourceLinks", [])],
            "third_harvest_county_page": SITE + "/criticalareas/explorer/" + st + "/" + d["slug"],
        }
        if st == "wa":
            rec["gma_planning_status"] = d.get("planningStatus")
        if d.get("statewideOverlays"):
            rec["statewide_overlays_checked"] = d["statewideOverlays"]
        records.append(rec)

records.sort(key=lambda r: (r["state"], r["county"]))
os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
counts = {STATES[s]: sum(1 for r in records if r["state"] == s.upper()) for s in STATES}
meta = {
    "title": "West Coast Critical Areas and Stream Buffer Index",
    "publisher": "Third Harvest Inc.",
    "website": SITE,
    "generated": datetime.date.today().isoformat(),
    "county_counts": counts,
    "total_counties": len(records),
    "description": "Open data release of Third Harvest Inc.'s multi-state, county by county critical areas buffer and code dataset for " + str(len(records)) + " verified West Coast counties (" + ", ".join(STATES[s] + " " + str(counts[STATES[s]]) + " of " + str({"wa": 39, "or": 36, "ca": 58, "id": 44, "mt": 56, "ut": 29, "wy": 23, "az": 15, "nv": 17, "hi": 5, "ak": 30, "nm": 33, "de": 3, "ri": 5, "ct": 9, "nh": 10, "vt": 14, "ma": 14, "co": 64, "nd": 53, "me": 16, "nj": 21, "md": 24, "sd": 66, "ny": 62, "wi": 72, "fl": 67, "wv": 55, "pa": 67, "ar": 75, "mn": 87, "sc": 46, "la": 64, "al": 67, "ok": 77, "ms": 82, "oh": 88, "in": 92, "ne": 93, "nc": 100, "va": 133, "tx": 254, "ia": 99, "ks": 105, "tn": 95, "il": 102, "ky": 120}[s]) for s in STATES) + ").",
    "slogan": "Good land. Real value. Shared future.",
    "license": "CC BY 4.0",
    "note": "Advisory only. Buffer widths summarize each county's adopted code as reviewed on the date shown. Proposed changes are labeled in buffer_details. Not a legal determination.",
}
json.dump({"metadata": meta, "counties": records}, open(os.path.join(OUT, "data", "west_coast_critical_areas_index.json"), "w"), indent=2, ensure_ascii=False)

cols = ["state", "county", "fips", "fish_or_perennial_buffer", "nonfish_or_intermittent_buffer", "code_basis", "update_in_progress", "periodic_update_deadline", "last_reviewed", "primary_code_source", "third_harvest_county_page"]
with open(os.path.join(OUT, "data", "west_coast_critical_areas_index.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    for r in records:
        codes = primary_source(r)
        row = {k: r.get(k) for k in cols}
        row["primary_code_source"] = (codes[0]["label"] + " " + codes[0]["url"]) if codes else ""
        w.writerow(row)

for st, name in STATES.items():
    rows = [r for r in records if r["state"] == st.upper()]
    with open(os.path.join(OUT, "data", name.lower().replace(" ", "_") + "_counties.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in rows:
            codes = primary_source(r)
            row = {k: r.get(k) for k in cols}
            row["primary_code_source"] = (codes[0]["label"] + " " + codes[0]["url"]) if codes else ""
            w.writerow(row)
print(json.dumps(meta, indent=2))
