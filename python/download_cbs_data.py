"""
Download and clean the CBS migration data (2006-2025).

Source: CBS StatLine (Statistics Netherlands), open data API https://opendata.cbs.nl
  - Table 03742     : Immigration and emigration; age, marital status, country of birth; 1995-2022
  - Table 85469NED  : Immigration and emigration; age, marital status, country of birth; 2020-2025
  - Table 85287ENG  : the same data with English labels, used only to translate
                      the country names into English

Both tables have the same layout and give identical figures for 2020-2022, so:
  2006-2019 come from table 03742 and 2020-2025 from table 85469NED.

Cleaning steps:
  1. Keep only the totals for sex, age and marital status (all people).
  2. Keep one row per country of birth (continent totals are left out,
     so the countries add up exactly to the national total).
  3. Translate country names to English and add the continent.
  4. Drop rows where CBS has no figure (for example, a country that did not exist yet).
  5. Save as data/migration_by_country_of_birth.csv

How to run (from the main folder of the project; needs internet):
    python python/download_cbs_data.py
"""

import csv
import json
import urllib.request
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
OUTPUT = PROJECT / "data" / "migration_by_country_of_birth.csv"

API = "https://opendata.cbs.nl/ODataApi/odata/"
FIRST_YEAR, LAST_YEAR = 2006, 2025

# CBS codes for "total" in each dimension
TOTAL_SEX, TOTAL_AGE, TOTAL_MARITAL_STATUS = "T001038", "10000", "T001019"
NETHERLANDS = "G008691"

# CBS groups the countries of birth by continent (CategoryGroupID)
CONTINENTS = {10: "Europe", 11: "Africa", 12: "Americas", 13: "Asia", 14: "Oceania"}

# Emigration column names differ slightly between the two tables
EMIGRATION_COLUMNS = ["EmigratieInclusiefAdministratieveC_2", "EmigratieInclAdmCorrecties_2"]


def get_json(url):
    """Download a URL and return the JSON. Follows CBS paging (odata.nextLink)."""
    rows = []
    while url:
        with urllib.request.urlopen(url.replace(" ", "%20").replace("'", "%27")) as response:
            page = json.load(response)
        rows.extend(page["value"])
        url = page.get("odata.nextLink")
    return rows


def download_table(table_id):
    """Download the totals (all sexes, ages, marital statuses) for every country of birth."""
    filters = (f"$filter=Geslacht eq '{TOTAL_SEX}'"
               f" and LeeftijdOp31December eq '{TOTAL_AGE}'"
               f" and BurgerlijkeStaat eq '{TOTAL_MARITAL_STATUS}'")
    return get_json(f"{API}{table_id}/TypedDataSet?{filters}")


def english_names():
    """Country code -> English name, from the English version of the table."""
    names = {row["Key"].strip(): row["Title"].strip()
             for row in get_json(API + "85287ENG/CounrtyOfBirth")}  # (sic: CBS spelling)
    names = {code: name.replace(" (old)", " (former)") for code, name in names.items()}
    names[NETHERLANDS] = "Netherlands"
    return names


def continents(*table_ids):
    """Country code -> continent, for every country in the given tables."""
    result = {NETHERLANDS: "Europe"}
    for table_id in table_ids:
        for row in get_json(API + table_id + "/Geboorteland"):
            group = row.get("CategoryGroupID")
            if group in CONTINENTS:
                result[row["Key"].strip()] = CONTINENTS[group]
    return result


def clean(raw_rows, first_year, last_year, names, continent_of):
    """Turn raw CBS rows into clean records for the chosen years."""
    records = []
    for row in raw_rows:
        code = row["Geboorteland"].strip()
        year = int(row["Perioden"][:4])
        immigration = row["Immigratie_1"]
        emigration = next(row[c] for c in EMIGRATION_COLUMNS if c in row)

        if not first_year <= year <= last_year:
            continue
        if code not in continent_of:      # a continent or other total, not a country
            continue
        if immigration is None:           # CBS has no figure for this country/year
            continue

        records.append({
            "year": year,
            "country_code": code,
            "country_of_birth": names[code],
            "continent": continent_of[code],
            "immigration": immigration,
            "emigration": emigration,
            "net_migration": immigration - emigration,
        })
    return records


def main():
    print("Downloading CBS tables ...")
    old_table = download_table("03742")      # 1995-2022
    new_table = download_table("85469NED")   # 2020-2025
    names = english_names()
    continent_of = continents("03742", "85469NED")

    records = (clean(old_table, FIRST_YEAR, 2019, names, continent_of)
               + clean(new_table, 2020, LAST_YEAR, names, continent_of))
    records.sort(key=lambda r: (r["year"], r["country_of_birth"]))

    OUTPUT.parent.mkdir(exist_ok=True)
    with open(OUTPUT, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)

    print(f"Saved {len(records):,} rows to {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
