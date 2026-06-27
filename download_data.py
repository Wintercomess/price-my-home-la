"""
download_data.py — fetch ALL LA County single-family home records for PriceMyHome LA.

Source: LA County Assessor public parcel layer (open data, no API key needed)
  https://public.gis.lacounty.gov/public/rest/services/LACounty_Cache/LACounty_Parcel/MapServer/0

Why "all": the layer is geographically ordered, so taking the first N rows gives
one corner of the county. We page through every single-family record (~250k) so
the sample is county-wide; the notebook does sampling/cleaning later.

Robustness: we paginate by OBJECTID (an indexed key) so it stays fast at any
depth. The server occasionally returns an empty page by mistake; we retry empty
pages until we have reached the known total count, so the download never stops
short.

Output: la_homes_raw.csv next to this script (~30 MB). Takes ~2-3 minutes.
Run:  pip install requests   then   python download_data.py
Safe to re-run; it overwrites the CSV.
"""

import csv
import os
import time
import requests

SERVICE = (
    "https://public.gis.lacounty.gov/public/rest/services/"
    "LACounty_Cache/LACounty_Parcel/MapServer/0/query"
)

BASE_WHERE = "UseCode='0101'"     # single-family residences only

OUT_FIELDS = ",".join([
    "OBJECTID",
    "SitusCity", "SitusZIP",
    "YearBuilt1", "Units1", "Bedrooms1", "Bathrooms1", "SQFTmain1",
    "QualityClass1",
    "Roll_Year", "Roll_LandValue", "Roll_ImpValue",
    "Roll_LandBaseYear", "Roll_ImpBaseYear",
    "CENTER_LAT", "CENTER_LON",
    "Shape.STArea()",
])

PAGE = 1000
OUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "la_homes_raw.csv")


def get_total():
    return requests.get(
        SERVICE,
        params={"where": BASE_WHERE, "returnCountOnly": "true", "f": "json"},
        timeout=60,
    ).json()["count"]


def fetch_page(last_oid):
    """One keyset page after last_oid. Returns the feature list (may be empty)."""
    params = {
        "where": f"{BASE_WHERE} AND OBJECTID>{last_oid}",
        "outFields": OUT_FIELDS,
        "orderByFields": "OBJECTID",
        "returnGeometry": "false",
        "resultRecordCount": PAGE,
        "f": "json",
    }
    r = requests.get(SERVICE, params=params, timeout=120)
    r.raise_for_status()
    data = r.json()
    if "error" in data:
        raise RuntimeError(data["error"])
    return [f["attributes"] for f in data.get("features", [])]


def main():
    total = get_total()
    print(f"Total single-family records to fetch: {total:,}")

    seen = set()
    rows = []
    last_oid = -1
    empty_streak = 0

    while len(rows) < total:
        try:
            page = fetch_page(last_oid)
        except Exception as e:
            print(f"\n  error after OID {last_oid} ({e}); retrying")
            time.sleep(2)
            continue

        if not page:
            # Empty page before reaching total -> almost always a transient blip.
            empty_streak += 1
            if empty_streak >= 8:
                print(f"\n  giving up after {empty_streak} empty pages at OID {last_oid}")
                break
            time.sleep(1.5)
            continue
        empty_streak = 0

        for rec in page:
            oid = rec["OBJECTID"]
            if oid not in seen:
                seen.add(oid)
                rows.append(rec)
        last_oid = page[-1]["OBJECTID"]
        print(f"  fetched {len(rows):,} / {total:,}", end="\r")
        time.sleep(0.1)

    print(f"\nDone. {len(rows):,} records (target {total:,}).")

    for row in rows:
        land = row.get("Roll_LandValue") or 0
        imp = row.get("Roll_ImpValue") or 0
        row["assessed_value"] = land + imp
        if "Shape.STArea()" in row:
            row["lot_sqft"] = row.pop("Shape.STArea()")

    fieldnames = list(rows[0].keys())
    with open(OUT_PATH, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved -> {OUT_PATH}")


if __name__ == "__main__":
    main()
