"""
scrape_kmhfr.py — NOT runnable in this sandbox (kmhfl.health.go.ke is not on
the sandbox's allowed network list). Run this on your own machine, which has
normal internet access, to pull real facility data at scale.

How KMHFR actually works (found by inspection):
  - The public facility list at https://kmhfr.health.go.ke/public/facilities
    is a client-side rendered (Next.js) page — the raw HTML doesn't contain
    the facility list, so it can't be scraped directly.
  - Individual facility DETAIL pages, e.g.
    https://kmhfr.health.go.ke/public/facilities/<uuid>, ARE server-rendered
    and contain real, structured data: name, county, sub-county, ward,
    facility type, KEPH level, and — for many (not all) facilities —
    latitude/longitude.
  - This means the practical way to build a real, large dataset is:
      1. Get a list of facility UUIDs (e.g. from KMHFR's own data exports,
         which list facility codes/names even where they don't have a
         download URL, or from Google-indexed facility pages).
      2. Fetch each detail page and parse out the fields below.

This script demonstrates step 2. You still need a list of UUIDs from
somewhere (KMHFR search, a sitemap, or the Excel/CSV export mentioned in
the README's Data sources section).

Usage (on a machine with normal internet access):
    pip install requests beautifulsoup4
    python scrape_kmhfr.py --uuids uuid1 uuid2 uuid3 ... --out kenya_facilities.csv
"""

import argparse
import csv
import re
import time

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://kmhfl.health.go.ke/public/facilities/{}"


def parse_facility(html, uuid):
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text("\n")

    def field(label):
        m = re.search(rf"{label}\n([^\n]+)", text)
        return m.group(1).strip() if m else None

    name_tag = soup.find("h1")
    name = name_tag.get_text(strip=True) if name_tag else None

    lat = field("Latitude")
    lon = field("Longitude")

    return {
        "facility_id": f"KMHFR-{uuid[:8]}",
        "name": name,
        "county": field("County"),
        "sub_county": field("Sub County"),
        "facility_type": field("Facility Type"),
        "keph_level": field("Keph Level"),
        "latitude": lat if lat and lat != "-" else "",
        "longitude": lon if lon and lon != "-" else "",
        "source_url": BASE_URL.format(uuid),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--uuids", nargs="+", required=True, help="Facility UUIDs to fetch")
    parser.add_argument("--out", default="kenya_facilities.csv")
    parser.add_argument("--delay", type=float, default=1.0, help="Seconds between requests (be polite)")
    args = parser.parse_args()

    rows = []
    for uuid in args.uuids:
        resp = requests.get(BASE_URL.format(uuid), timeout=15)
        resp.raise_for_status()
        row = parse_facility(resp.text, uuid)
        rows.append(row)
        print(f"Fetched: {row['name']} ({row['county']}) -> lat={row['latitude']} lon={row['longitude']}")
        time.sleep(args.delay)

    with open(args.out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nSaved {len(rows)} facilities -> {args.out}")


if __name__ == "__main__":
    main()
