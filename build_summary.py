#!/usr/bin/env python3
"""Build 2027_West_Coast_Stream_Buffer_Index.md from data/west_coast_critical_areas_index.json.
Every value is copied from the dataset; summary ranges are computed from the recorded values."""
import json, os, re, csv, statistics, collections

OUT = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(OUT, "data", "west_coast_critical_areas_index.json")))
meta, recs = d["metadata"], d["counties"]
SITE = "https://thirdharvest.farm"

src = {}
for f in ["washington_counties.csv", "oregon_counties.csv", "california_counties.csv", "idaho_counties.csv", "montana_counties.csv", "utah_counties.csv", "wyoming_counties.csv", "arizona_counties.csv", "nevada_counties.csv", "hawaii_counties.csv", "alaska_counties.csv", "new_mexico_counties.csv", "delaware_counties.csv", "rhode_island_counties.csv", "connecticut_counties.csv"]:
    for r in csv.DictReader(open(os.path.join(OUT, "data", f))):
        src[(r["state"], r["county"])] = r["primary_code_source"]

def nums(v):
    if not v or "No adopted" in v or "Site-specific" in v:
        return None
    n = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", v)]
    if "SPTH" in v:
        n = [x for x in n if x != 1]
    return (min(n), max(n)) if n else None

def fmt(x):
    return str(int(x)) if x == int(x) else str(x)

def cell(s):
    return (s or "").replace("|", "/").strip()

def citation(c):
    if c["state"] == "WA":
        s = src.get((c["state"], c["county"]), "")
        # primary_code_source is "label url"
        m = re.search(r"\s(https?://\S+)$", s)
        if m:
            return "[" + cell(s[:m.start()]) + "](" + m.group(1) + ")"
        return cell(s)
    return cell(c.get("code_basis"))

STATES = [("WA", "Washington", 39), ("OR", "Oregon", 36), ("CA", "California", 58), ("ID", "Idaho", 44), ("MT", "Montana", 56), ("UT", "Utah", 29), ("WY", "Wyoming", 23), ("AZ", "Arizona", 15), ("NV", "Nevada", 17), ("HI", "Hawaii", 5), ("AK", "Alaska", 30), ("NM", "New Mexico", 33), ("DE", "Delaware", 3), ("RI", "Rhode Island", 5), ("CT", "Connecticut", 9), ("NH", "New Hampshire", 10), ("VT", "Vermont", 14), ("MA", "Massachusetts", 14), ("CO", "Colorado", 64), ("ND", "North Dakota", 53), ("ME", "Maine", 16), ("NJ", "New Jersey", 21), ("MD", "Maryland", 24), ("SD", "South Dakota", 66), ("NY", "New York", 62), ("WI", "Wisconsin", 72), ("FL", "Florida", 67), ("WV", "West Virginia", 55), ("PA", "Pennsylvania", 67), ("AR", "Arkansas", 75), ("MN", "Minnesota", 87), ("SC", "South Carolina", 46), ("LA", "Louisiana", 64), ("AL", "Alabama", 67), ("OK", "Oklahoma", 77), ("MS", "Mississippi", 82)]
L = []
L.append("# 2027 West Coast Stream Buffer Index")
L.append("")
L.append("Adopted stream buffer and riparian setback widths for **all 412 counties of Washington, Oregon, California, Idaho, Montana, Utah, Wyoming, Arizona, Nevada, Hawaii, Alaska, New Mexico, Delaware, Rhode Island, Connecticut and New Hampshire** (Washington 39 of 39, Oregon 36 of 36, California 58 of 58, Idaho 44 of 44, Montana 56 of 56, Utah 29 of 29, Wyoming 23 of 23, Arizona 15 of 15, Nevada 17 of 17, Hawaii 5 of 5), with the county code each width comes from. Published by [Third Harvest Inc.](" + SITE + ") as part of the [West Coast Critical Areas and Stream Buffer Index](README.md) open dataset (CC BY 4.0).")
L.append("")
L.append("Dataset generated " + meta["generated"] + ". County records were last reviewed between " + min(c["last_reviewed"] for c in recs) + " and " + max(c["last_reviewed"] for c in recs) + ".")
L.append("")
L.append("## How to read this index")
L.append("")
L.append("- **Fish or perennial stream**: Washington Type F streams; Oregon, California, Idaho, Montana, Utah, Wyoming, Arizona, Nevada, Hawaii, Alaska, New Mexico, Delaware, Rhode Island, Connecticut and New Hampshire fish-bearing or perennial streams.")
L.append("- **Non-fish or intermittent stream**: Washington Type N streams; Oregon, California, Idaho, Montana, Utah, Wyoming, Arizona, Nevada, Hawaii, Alaska, New Mexico, Delaware, Rhode Island, Connecticut and New Hampshire intermittent or other streams.")
L.append("- Widths are in feet unless the value says otherwise (for example, Kittitas County, Washington uses one site-potential tree height, SPTH, with a minimum).")
L.append("- **Site-specific** means the county sets the buffer case by case. **No adopted numeric width** means the county code reviewed does not set one countywide number; narrower or area-specific rules may still apply and are listed in each county's buffer details in the JSON file and on its county page.")
L.append("- Ranges such as \"50 to 150\" are the range recorded in the adopted code, which can vary by stream size, zoning, land use intensity or shoreline designation.")
L.append("")

# Summary table
L.append("## Summary by state")
L.append("")
L.append("| State | Counties | Counties with an adopted numeric fish or perennial width | Fish or perennial width, lowest to highest value recorded (ft) | Median of recorded fish or perennial widths (ft) | Non-fish or intermittent width, lowest to highest value recorded (ft) |")
L.append("| --- | --- | --- | --- | --- | --- |")
stats = {}
for st, name, total in STATES:
    rows = [c for c in recs if c["state"] == st]
    f = [nums(c["fish_or_perennial_buffer"]) for c in rows]
    f = [x for x in f if x]
    nf = [nums(c["nonfish_or_intermittent_buffer"]) for c in rows]
    nf = [x for x in nf if x]
    mids = [(a + b) / 2 for a, b in f]
    stats[st] = dict(rows=rows, f=f, nf=nf)
    fr = (fmt(min(a for a, b in f)) + " to " + fmt(max(b for a, b in f))) if f else "None recorded"
    med = fmt(statistics.median(mids)) if mids else "None recorded"
    nfr = (fmt(min(a for a, b in nf)) + " to " + fmt(max(b for a, b in nf))) if nf else "None recorded"
    L.append("| [" + name + "](" + SITE + "/criticalareas/explorer/" + st.lower() + ") | " + str(len(rows)) + " of " + str(total) + " | " + str(len(f)) + " of " + str(len(rows)) + " | " + fr + " | " + med + " | " + nfr + " |")
L.append("")
L.append("The median is taken across counties that record a numeric width, using the midpoint of each county's recorded range.")
L.append("")

notes = {
 "WA": "Washington counties regulate streams under their critical areas ordinances (Growth Management Act, RCW 36.70A). 30 of the 39 Washington county records are marked as having a critical areas update in progress; see each county page for proposed changes.",
 "OR": "Oregon counties apply riparian setbacks under the statewide Goal 5 framework (OAR Chapter 660). Every Oregon county in this index records a numeric width.",
 "CA": "California has no single statewide county stream buffer standard, so county rules vary widely and many county codes set no countywide numeric width. California reports also check four statewide overlay layers: Alquist-Priolo Earthquake Fault Zones, the California Coastal Zone, CAL FIRE Fire Hazard Severity Zones, and Seismic Hazard Zones.",
 "MT": "Montana has no statewide critical areas statute. Each Montana county entry is read from that county's adopted subdivision, zoning or development rules. Where no countywide numeric stream or riparian setback was verified, the county code band is drawn at 0 ft and the record says so. The Montana Natural Streambed and Land Preservation Act (310 Law), the Streamside Management Zone Law, the Lakeshore Protection Act and floodplain rules may also apply. Montana reports also check four statewide overlay layers: Montana DNRC Water Rights and Points of Diversion, Conservation Easements and Public-Land Adjacency (USFS/BLM/State Trust), Montana FWP Wildlife/Habitat Overlays (Sage-Grouse core areas and big-game winter range), and Montana DNRC Wildfire Risk / WUI.",
 "UT": "Utah has no single statewide county stream setback. Each Utah county entry is read from that county's adopted sensitive lands, zoning, land use or development rules. Where no countywide numeric stream or riparian setback was verified, the county code band is drawn at 0 ft and the record says so; overlay, district, shoreline or use-specific setbacks are disclosed in each county's buffer details. The Utah stream channel alteration permit requirement (Utah Code 73-3-29 and Utah Administrative Code R655-13) and FEMA NFIP floodplain rules may also apply. Utah reports also check statewide overlay layers for Utah Division of Water Rights water rights and points of diversion, conservation easements and public-land adjacency (USFS/BLM/SITLA State Trust), Utah Division of Wildlife Resources sage-grouse and big-game habitat, and Utah Division of Forestry, Fire and State Lands wildfire risk / WUI.",
 "WY": "Wyoming has no statewide county stream setback requirement. Each Wyoming county entry is read from that county's adopted subdivision, zoning, land use or development rules. Where no countywide numeric stream or riparian setback was verified, the county code band is drawn at 0 ft and the record says so; use-specific, district or case-by-case setbacks are disclosed in each county's buffer details. Clean Water Act Section 404 authorization, Wyoming Department of Environmental Quality Section 401 water quality certification, Wyoming State Engineer's Office water rights administration and FEMA NFIP floodplain rules may also apply. Wyoming reports also check statewide overlay layers for Wyoming State Engineer's Office water rights disclosure, conservation easements and public-land adjacency, Wyoming Game and Fish Department sage-grouse core areas and crucial big-game range, and wildland-urban interface.",
 "AZ": "Arizona has no single statewide county stream setback. Each Arizona county entry is read from that county's adopted floodplain, flood damage prevention, erosion-hazard, zoning or riparian rules, chiefly those of the county flood control district. Where no single countywide numeric stream, wash or riparian setback applies to every mapped USGS NHD line, the county code band is drawn at 0 ft and the record says so; floodway, erosion-hazard or watercourse-specific setbacks are disclosed in each county's buffer details. Clean Water Act Section 404 authorization, Arizona Department of Environmental Quality Section 401 water quality certification and FEMA NFIP floodplain rules may also apply. Arizona reports also check statewide overlay layers for Arizona Department of Water Resources Active Management Areas and registered wells, BLM Arizona surface management and State Trust land, conservation easements, USFWS critical habitat, and wildland-urban interface.",
 "NV": "Nevada has no single statewide county stream setback. Each Nevada county entry is read from that county's adopted floodplain, flood damage prevention, zoning, subdivision or drainage rules. Where no single countywide numeric stream, wash or riparian setback applies to every mapped USGS NHD line, the county code band is drawn at 0 ft and the record says so; floodway, erosion-hazard, drainage-easement or watercourse-specific setbacks are disclosed in each county's buffer details. Clean Water Act Section 404 authorization, Nevada Division of Environmental Protection water-quality review, Nevada Division of State Lands navigable-water review and FEMA NFIP floodplain rules may also apply. Nevada reports also check statewide overlay layers for Nevada Division of Water Resources water rights, hydrographic basins and designated groundwater basins, conservation easements and public-land adjacency including the TRPA Lake Tahoe Basin boundary, Greater Sage-Grouse habitat and USFWS critical habitat, and wildfire risk and wildland-urban interface.",
 "HI": "Hawaii has no single statewide numeric stream setback for every county. State land use starts with HRS Chapter 205, which classifies land into Urban, Rural, Agricultural and Conservation districts, and the Conservation District is administered under HAR Chapter 13-5. Shoreline setbacks are regulated under HRS Chapter 205A, including shoreline setbacks of not less than 40 feet under HRS Section 205A-43, and each county adopts its own shoreline setback rules, which can depend on the annual coastal erosion rate, lot depth, or a mapped erosion hazard line. Where no single countywide numeric stream width applies to every mapped USGS NHD line, the county code band is drawn at 0 ft and the adopted shoreline rules are disclosed. Kalawao County is the Kalaupapa peninsula; HRS Section 326-34 places it under the jurisdiction and control of the Department of Health, and Kalawao has no elected county council. Hawaii reports also check statewide overlay layers for State Land Use Districts and Conservation District subzones, the Coastal Zone Management Special Management Area, Commission on Water Resource Management streams and groundwater management areas under HRS Chapter 174C, and lava flow hazard zones.",
 "NH": "New Hampshire counties do not enact countywide land-use zoning, except in unincorporated places. Wetlands are regulated statewide by NHDES under RSA 482-A (Fill and Dredge in Wetlands). Shorelands are regulated statewide by NHDES under RSA 483-B (Shoreland Water Quality Protection Act). Those shoreland widths apply inside the protected shoreland of public waters, not to every mapped USGS NHD line, so the statewide rule band is drawn at 0 ft. Best available science is the data; Best Available Guidance is what we do with that data.",
 "VT": "Vermont counties do not administer town zoning; land-use authority is municipal. Wetlands are regulated statewide by Vermont DEC under the Vermont Wetland Rules: a 100 foot buffer zone is established contiguous to a Class I wetland, and a 50 foot buffer zone is established contiguous to a Class II wetland. The Shoreland Protection Act protects land within 250 feet of the mean water level of a lake greater than 10 acres. Those wetland and shoreland widths apply to mapped significant wetlands and protected lakes, not to every mapped USGS NHD line, so the statewide rule band is drawn at 0 ft. Best available science is the data; Best Available Guidance is what we do with that data.",
 "CT": "Connecticut has no county-level land-use government. The nine planning regions are county equivalents. Inland wetlands and watercourses are regulated by each town's inland wetlands agency under the Inland Wetlands and Watercourses Act, CGS sections 22a-36 to 22a-45. Coastal resources are under the Connecticut Coastal Management Act, CGS sections 22a-90 to 22a-111, and tidal wetlands are under CGS sections 22a-28 to 22a-35, plus municipal zoning and floodplain regulations. Where no single numeric width applies to every mapped USGS NHD line, the rule band is drawn at 0 ft and the adopted rules are disclosed. Best available science is the data; Best Available Guidance is what we do with that data.",
 "RI": "Rhode Island has no county-level land-use government. Counties are geographic subdivisions. Freshwater wetland buffers and jurisdictional setbacks are statewide under RIDEM Freshwater Wetlands Rules, 250-RICR-150-15-3, and coastal buffers and features are under the RI CRMC Coastal Resources Management Program, 650-RICR-20-00-1, plus municipal zoning and floodplain ordinances. Where no single numeric width applies to every mapped USGS NHD line, the statewide rule band is drawn at 0 ft and the adopted widths are disclosed. Best available science is the data; Best Available Guidance is what we do with that data.",
 "DE": "Delaware has no single statewide numeric stream or wetland buffer for every county. County ordinances and formalized county processes come first: New Castle County Unified Development Code Article 10 riparian buffer areas, Kent County Code Chapter 187 wetland and riparian buffers, and Sussex County Code Section 115-193 resource buffers. Where no single countywide numeric width applies to every mapped USGS NHD line, the county code band is drawn at 0 ft and the adopted widths are disclosed. Best available science is the data; Best Available Guidance is what we do with that data.",
 "NM": "New Mexico has no single statewide county stream or arroyo setback. County ordinances and formalized county processes come first, chiefly county flood damage prevention ordinances. Where no countywide numeric stream or arroyo setback was verified, the county code band is drawn at 0 ft and the record says so. Where a county has no formalized local process or no public county parcel service, parcel lookups use Best Available Guidance. Best available science is the data; Best Available Guidance is what we do with that data.",
 "AK": "Alaska has no single statewide numeric stream setback for every borough or census area. Borough ordinances and statewide statutes both apply. The Alaska Department of Fish and Game keeps the Catalog of Waters Important for the Spawning, Rearing or Migration of Anadromous Fishes under AS 16.05.871. The Alaska Forest Resources and Practices Act, AS 41.17 and 11 AAC 95, sets riparian standards by region. Where a borough or census area has no public tax parcel roll, Best Available Guidance applies: best available science is the data; Best Available Guidance is what we do with that data. Where no single boroughwide numeric stream width applies to every mapped USGS NHD line, the code band is drawn at 0 ft and the adopted rules are disclosed.",
 "ID": "Idaho has no single statewide county stream setback. Each Idaho county entry is read from that county's adopted code. Where no countywide numeric stream or riparian setback was verified, the county code band is drawn at 0 ft and the record says so. Idaho Stream Channel Protection Act and Idaho Forest Practices Act stream protection zones may also apply.",
 "CO": "Colorado counties regulate development near streams, rivers, lakes and wetlands through their own land use, zoning, subdivision and floodplain rules. There is no single statewide county stream setback. County adopted rules come first. Where a county has no verified countywide numeric stream setback, the County code band is drawn at 0 ft and floodplain, Clean Water Act Section 404 and Colorado Section 401 rules are disclosed. Best available science is the data; best available guidance is what we do with that data.",
 "MA": "Massachusetts land-use authority sits with cities and towns, not counties. Local Conservation Commissions administer the Wetlands Protection Act, M.G.L. c. 131, section 40, and 310 CMR 10.00, including the 100-foot Buffer Zone, and any local wetlands bylaw. The Rivers Protection Act, 310 CMR 10.58, sets a 200-foot Riverfront Area along perennial rivers and streams, or 25 feet in designated densely developed areas. Those widths apply to protected wetland resource areas and perennial rivers, not to every mapped hydrography line, so the statewide rule band on mapped stream lines is drawn at 0 ft. Best available science is the data; Best Available Guidance is what we do with that data.",
 "ND": "North Dakota counties regulate development near streams, rivers, lakes and wetlands through their own zoning, subdivision and floodplain rules. There is no single statewide county stream setback. County adopted rules come first. Thirteen counties record a verified numeric shoreline or riparian setback of 50 or 100 ft. Where a county has no verified countywide numeric stream setback, the County code band is drawn at 0 ft and the gap is disclosed under Best Available Guidance. Best available science is the data; best available guidance is what we do with that data.",
 "ME": "Maine counties do not administer countywide zoning. Municipal shoreland zoning applies in organized places under the Maine Mandatory Shoreland Zoning Act (38 M.R.S. sections 435-449; 06-096 C.M.R. ch. 1000), and Land Use Planning Commission standards apply in the unorganized territory. Shoreland setbacks are disclosed from those rules, and the mapped code band is drawn at 0 ft because those widths apply to shoreland zones of protected resources, not to every mapped hydrography line. Best available science is the data; best available guidance is what we do with that data.",
 "SD": "South Dakota county ordinances and formalized county processes come first (SDCL ch. 11-2 county zoning and SDCL ch. 11-3 subdivision plats). Inside an incorporated municipality, the municipality's adopted ordinances also apply, and tribal or federal jurisdiction applies on tribal and federal lands. South Dakota has no statewide riparian or shoreline buffer law. Eight counties record a local water-related setback in their zoning ordinance. Where a county sets no single countywide numeric width, the county page says: No single countywide numeric width is set. County floodplain ordinances, FEMA floodplain mapping, USGS NHD streams, and the USFWS National Wetlands Inventory are screened on every parcel. Best Available Guidance is used only where a county has no formalized local process or lacks local parcel or code data. Best available science is the data; best available guidance is what we do with that data.",
 "NY": "New York is a home-rule state: towns, villages and cities generally adopt stream, lake and shoreline buffers, and counties usually do not zone private land. County ordinances and formal county processes come first, then the adopted rules of the town, village or city. NYSDEC Protection of Waters (ECL Article 15; 6 NYCRR Part 608) regulates disturbance of the bed and banks of protected streams. NYSDEC regulates a 100-foot adjacent area around jurisdictional freshwater wetlands outside the Adirondack Park, where the Adirondack Park Agency administers freshwater wetlands. Where no single countywide numeric width is set, the county page says so. Best available science is the data; best available guidance is what we do with that data.",
 "WI": "Wisconsin counties administer shoreland zoning (Wis. Stat. 59.692; Wis. Admin. Code ch. NR 115) and floodplain zoning (Wis. Stat. 87.30; NR 116) in unincorporated towns, and cities and villages administer zoning, shoreland-wetland zoning (NR 117) and floodplain zoning inside incorporated areas. NR 115 sets a statewide minimum shoreland structure setback of 75 ft from the ordinary high-water mark, with a 35 ft vegetative buffer zone. Milwaukee County has no unincorporated towns, so its cities and villages administer local zoning and no single countywide numeric width is set. County ordinances and formalized county processes come first. Best Available Guidance is used only where the responsible jurisdiction has no formalized local process or lacks local parcel or code data. Best available science is the data; best available guidance is what we do with that data.",
 "FL": "Florida county comprehensive plans and land development codes come first in unincorporated areas, and municipal land development regulations apply inside incorporated municipalities. Wetland impacts are reviewed through the Environmental Resource Permit program (Part IV, Ch. 373, F.S.; Ch. 62-330, F.A.C.) by the water management districts and FDEP, and state wetland delineation follows Ch. 62-340, F.A.C. Where no countywide numeric buffer width is verified, the record states that no single countywide numeric width is set. County ordinances and formalized county processes come first. Best Available Guidance is used only where the responsible jurisdiction has no formalized local process or lacks local parcel or code data. Best available science is the data; best available guidance is what we do with that data.",
 "WV": "West Virginia county ordinances and formalized county processes come first: county floodplain ordinances adopted under W. Va. Code 7-1-3v, and subdivision and zoning ordinances where a county has adopted them. Inside an incorporated municipality, municipal ordinances apply. Where a county has no single countywide numeric buffer width, the report says so and uses Best Available Guidance from official records, with WVDEP Section 401 certification and USACE Section 404 review noted.",
 "AR": "Arkansas county ordinances and formalized county processes come first: adopted county floodplain ordinances, and subdivision, planning and zoning ordinances where a county has adopted them. Inside an incorporated municipality, municipal ordinances apply. Where a county has no single countywide numeric buffer width, the record says so and uses Best Available Guidance from official records, with ADEQ Section 401 certification and USACE Section 404 review noted. Best available science is the data; best available guidance is what we do with that data.",
 "PA": "Pennsylvania county subdivision and land development ordinances (SALDOs), county planning review and county conservation district processes come first, and the municipality containing the parcel administers zoning and floodplain ordinances. Philadelphia is a consolidated city-county outside the Municipalities Planning Code and uses its own subdivision, zoning and floodplain rules. Where no single countywide numeric buffer width is set, the record says so and uses Best Available Guidance from official records. Best available science is the data; best available guidance is what we do with that data.",
 "MD": "Maryland county ordinances and formalized county processes come first. In the 17 Chesapeake and Atlantic Coastal Bays Critical Area jurisdictions, tidal waters, tidal wetlands and tributary streams inside the Critical Area carry the 100-ft Buffer, and the 200-ft Expanded Buffer where it applies (COMAR 27.01.09.01). The seven non-tidal jurisdictions use their recorded local stream widths where one is set, together with MDE nontidal wetland buffers of 25 ft, or 100 ft for Wetlands of Special State Concern. Where no single countywide numeric stream width is set, the record says so. Best available science is the data; best available guidance is what we do with that data.",
 "NJ": "New Jersey counties do not administer general zoning. Municipal land-use ordinances apply under the Municipal Land Use Law, N.J.S.A. 40:55D-1 et seq., together with statewide NJDEP riparian zones of 300 ft, 150 ft or 50 ft by water classification, freshwater wetland transition areas, and Pinelands, Highlands, CAFRA and Meadowlands rules where those mapped areas apply. Those widths depend on water classification and do not apply to every mapped hydrography line, so the mapped code band is drawn at 0 ft. Best available science is the data; best available guidance is what we do with that data.",
 "MN": "Minnesota county ordinances and formalized county processes come first. In Minnesota, county ordinances apply in unincorporated areas and cities administer shoreland and zoning inside municipal boundaries. Where a county has no single countywide numeric buffer width, the record says so and uses Best Available Guidance from official records. Best available science is the data; best available guidance is what we do with that data.",
 "SC": "South Carolina county ordinances and formalized county processes come first. County ordinances apply in unincorporated areas, and municipal ordinances apply inside cities and towns. Where a county has no single countywide numeric buffer width, the record says so and uses Best Available Guidance from official records. Best available science is the data; best available guidance is what we do with that data.",
 "LA": "Louisiana parish ordinances and formal parish processes come first. Parish ordinances apply in unincorporated areas, and municipal ordinances apply inside cities and towns. Where a parish has no parishwide numeric buffer width, the record says so and uses Best Available Guidance from official records. Best available science is the data; best available guidance is what we do with that data.",
 "MS": "Mississippi county ordinances and formalized county processes come first. County ordinances apply in unincorporated areas, and municipal ordinances apply inside incorporated municipalities. Where a county has no single countywide numeric buffer width, the record says so and uses Best Available Guidance from official records. Best available science is the data; best available guidance is what we do with that data.",
 "OK": "Oklahoma county ordinances and formalized county processes come first. County floodplain administration and county rules apply in unincorporated areas, and municipal ordinances apply inside cities and towns. Where a county has no single countywide numeric buffer width, the record says so and uses Best Available Guidance from official records. Best available science is the data; best available guidance is what we do with that data.",
 "AL": "Alabama county ordinances and formalized county processes come first. County subdivision regulations and county floodplain administration apply in unincorporated areas, and municipal ordinances apply inside city limits or a municipal planning jurisdiction. Where a county has no single countywide numeric buffer width, the record says so and uses Best Available Guidance from official records. Best available science is the data; best available guidance is what we do with that data.",
}

for st, name, total in STATES:
    rows = stats[st]["rows"]
    L.append("## " + name + " (" + str(len(rows)) + " of " + str(total) + " counties)")
    L.append("")
    L.append(notes[st])
    L.append("")
    f = stats[st]["f"]
    numeric = [(c, nums(c["fish_or_perennial_buffer"])) for c in rows if nums(c["fish_or_perennial_buffer"])]
    if numeric:
        hi = max(b for c, (a, b) in numeric)
        lo = min(a for c, (a, b) in numeric)
        widest = [c["county"].replace(" County", "") for c, (a, b) in numeric if b == hi]
        narrow = [c["county"].replace(" County", "") for c, (a, b) in numeric if a == lo]
        L.append("Adopted numeric fish or perennial widths run from " + fmt(lo) + " ft (" + ", ".join(narrow) + ") to " + fmt(hi) + " ft (" + ", ".join(widest) + ").")
        L.append("")
    nonnum = collections.Counter(c["fish_or_perennial_buffer"] for c in rows if not nums(c["fish_or_perennial_buffer"]))
    if nonnum:
        L.append("Counties without one adopted numeric fish or perennial width: " + "; ".join(str(v) + " " + k.lower() for k, v in nonnum.items()) + ".")
        L.append("")
    L.append("| County | Fish or perennial (ft) | Non-fish or intermittent (ft) | Code citation | County page |")
    L.append("| --- | --- | --- | --- | --- |")
    for c in rows:
        L.append("| " + c["county"] + " | " + cell(c["fish_or_perennial_buffer"]) + " | " + cell(c["nonfish_or_intermittent_buffer"]) + " | " + citation(c) + " | [Explorer](" + c["third_harvest_county_page"] + ") |")
    L.append("")

L.append("## Data files")
L.append("")
L.append("- [data/west_coast_critical_areas_index.json](data/west_coast_critical_areas_index.json): all 412 counties with buffer details, sources and dates")
L.append("- [data/west_coast_critical_areas_index.csv](data/west_coast_critical_areas_index.csv): one row per county")
L.append("- State files: [Washington](data/washington_counties.csv), [Oregon](data/oregon_counties.csv), [California](data/california_counties.csv), [Idaho](data/idaho_counties.csv), [Montana](data/montana_counties.csv), [Utah](data/utah_counties.csv), [Wyoming](data/wyoming_counties.csv), [Arizona](data/arizona_counties.csv), [Nevada](data/nevada_counties.csv)")
L.append("- Free county pages and state guides: [" + SITE + "/criticalareas/explorer](" + SITE + "/criticalareas/explorer)")
L.append("")
L.append("## How to cite")
L.append("")
L.append("Third Harvest Inc. (2026). *2027 West Coast Stream Buffer Index: adopted stream buffer and riparian setback widths for 412 counties in Washington, Oregon, California, Idaho, Montana, Utah, Wyoming, Arizona, Nevada, Hawaii, Alaska, New Mexico, Delaware, Rhode Island, Connecticut and New Hampshire.* West Coast Critical Areas and Stream Buffer Index. " + SITE)
L.append("")
L.append("## Notes")
L.append("")
L.append("Advisory only. Buffer widths summarize each county's adopted code as reviewed on the date shown. This is not a legal determination, a survey, or a substitute for the county. Confirm with the county and the adopted code.")
L.append("")
L.append("Data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please credit Third Harvest Inc. and link to " + SITE + ".")
L.append("")
L.append("Good land. Real value. Shared future.")
L.append("")
open(os.path.join(OUT, "2027_West_Coast_Stream_Buffer_Index.md"), "w").write("\n".join(L))
print("wrote", len(L), "lines")
