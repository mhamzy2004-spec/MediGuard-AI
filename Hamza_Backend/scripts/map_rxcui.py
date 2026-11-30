
from pathlib import Path
from time import sleep
from collections import Counter

import httpx
from openpyxl import load_workbook


BASE_URL = "https://rxnav.nlm.nih.gov/REST"

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR / "datasets" /
    "MediGuard_AI_Medicine_Dataset_V4_Updated.xlsx"
)

OUTPUT_FILE = (
    BASE_DIR / "datasets" /
    "MediGuard_AI_Medicine_Dataset_V5_Mapped.xlsx"
)

cache = {}
stats = Counter()


def normalize_form(form):
    forms = {
        "tablet": "Oral Tablet",
        "capsule": "Oral Capsule",
        "extended-release tablet": "Extended Release Oral Tablet",
        "extended-release capsule": "Extended Release Oral Capsule",
        "enteric-coated tablet": "Delayed Release Oral Tablet"
    }

    return forms.get(form.lower().strip(), form)


def search_rxcui(client, query):
    response = client.get(
        f"{BASE_URL}/rxcui.json",
        params={"name": query}
    )

    response.raise_for_status()

    return response.json().get(
        "idGroup", {}
    ).get("rxnormId", [])


def get_details(client, rxcui):
    response = client.get(
        f"{BASE_URL}/rxcui/{rxcui}/properties.json"
    )

    response.raise_for_status()

    return response.json().get("properties", {})


def find_candidates(client, generic, strength, form):

    normalized_form = normalize_form(form)

    queries = [
        f"{generic} {strength} {normalized_form}",
        f"{generic} {strength} {form}"
    ]

    cache_key = tuple(queries)

    if cache_key in cache:
        return cache[cache_key]

    candidates = {}

    for query in dict.fromkeys(queries):

        ids = search_rxcui(client, query)
        sleep(0.2)

        for rxcui in ids:

            if rxcui in candidates:
                continue

            details = get_details(client, rxcui)
            sleep(0.2)

            if (
                details.get("tty") == "SCD"
                and details.get("suppress") == "N"
            ):
                candidates[rxcui] = details.get("name", "")

    cache[cache_key] = candidates

    return candidates


def main():

    workbook = load_workbook(INPUT_FILE)
    sheet = workbook["Medicines"]

    headers = {
        cell.value: cell.column
        for cell in sheet[1]
        if cell.value
    }

    extra_columns = [
        "candidate_rxcuis",
        "candidate_names",
        "mapping_notes"
    ]

    for name in extra_columns:

        if name not in headers:
            column = sheet.max_column + 1
            sheet.cell(1, column, name)
            headers[name] = column

    def read(row, name):
        return str(
            sheet.cell(row, headers[name]).value or ""
        ).strip()

    def write(row, name, value):
        sheet.cell(row, headers[name], value)

    with httpx.Client(timeout=20.0) as client:

        for row in range(2, sheet.max_row + 1):

            drug_id = read(row, "drug_id")
            generic = read(row, "generic_name")
            strength = read(row, "strength")
            form = read(row, "dosage_form")

            if not drug_id:
                continue

            print(f"Processing {drug_id}: {generic}")

            if not all([generic, strength, form]):
                status = "Incomplete Data"
                write(row, "rxnorm_match_status", status)
                stats[status] += 1
                continue

            try:

                candidates = find_candidates(
                    client, generic, strength, form
                )

                write(
                    row,
                    "candidate_rxcuis",
                    ", ".join(candidates.keys())
                )

                write(
                    row,
                    "candidate_names",
                    " | ".join(candidates.values())
                )

                if candidates:

                    status = "Needs Review"

                    write(
                        row,
                        "mapping_notes",
                        "Confirm ingredient, strength, form and release type."
                    )

                else:

                    status = "Unmatched"

                    write(
                        row,
                        "mapping_notes",
                        "No eligible SCD candidate returned."
                    )

            except httpx.HTTPError as error:

                status = "Retry Required"

                write(
                    row,
                    "mapping_notes",
                    str(error)
                )

            write(row, "rxnorm_match_status", status)

            stats[status] += 1

            print(f"Status: {status}")

            if row % 20 == 0:
                workbook.save(OUTPUT_FILE)

    workbook.save(OUTPUT_FILE)

    print("\n========== MAPPING SUMMARY ==========")

    for status, count in stats.items():
        print(f"{status}: {count}")

    print(f"\nOutput saved: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
