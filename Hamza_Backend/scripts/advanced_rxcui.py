
from pathlib import Path
from collections import Counter
from time import sleep

import httpx
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill


BASE_URL = "https://rxnav.nlm.nih.gov/REST"

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR / "datasets" /
    "MediGuard_AI_Medicine_Dataset_V6_Validated.xlsx"
)

OUTPUT_FILE = (
    BASE_DIR / "datasets" /
    "MediGuard_AI_Medicine_Dataset_V7_Advanced.xlsx"
)

stats = Counter()
search_cache = {}
details_cache = {}


def normalize_form(form):

    forms = {
        "tablet": "Oral Tablet",
        "capsule": "Oral Capsule",
        "extended-release tablet":
            "Extended Release Oral Tablet",
        "extended-release capsule":
            "Extended Release Oral Capsule",
        "enteric-coated tablet":
            "Delayed Release Oral Tablet",
        "softgel capsule": "Oral Capsule"
    }

    return forms.get(form.lower().strip(), form)


def approximate_search(client, query):

    if query in search_cache:
        return search_cache[query]

    response = client.get(
        f"{BASE_URL}/approximateTerm.json",
        params={
            "term": query,
            "maxEntries": 5
        }
    )

    response.raise_for_status()

    candidates = response.json().get(
        "approximateGroup", {}
    ).get("candidate", [])

    search_cache[query] = candidates

    sleep(0.3)

    return candidates


def get_details(client, rxcui):

    if rxcui in details_cache:
        return details_cache[rxcui]

    response = client.get(
        f"{BASE_URL}/rxcui/{rxcui}/properties.json"
    )

    response.raise_for_status()

    details = response.json().get("properties", {})

    details_cache[rxcui] = details

    sleep(0.3)

    return details


def find_advanced_candidates(
    client, generic, strength, form
):

    normalized_form = normalize_form(form)

    queries = [
        f"{generic} {strength} {normalized_form}",
        f"{generic} {strength} {form}"
    ]

    results = {}

    for query in dict.fromkeys(queries):

        candidates = approximate_search(client, query)

        for candidate in candidates:

            rxcui = candidate.get("rxcui")

            if not rxcui:
                continue

            details = get_details(client, rxcui)

            if details.get("tty") != "SCD":
                continue

            if details.get("suppress") != "N":
                continue

            score = float(candidate.get("score") or 0)

            if (
                rxcui not in results
                or score > results[rxcui]["score"]
            ):

                results[rxcui] = {
                    "name": details.get("name", ""),
                    "score": score
                }

    return results


def main():

    workbook = load_workbook(INPUT_FILE)
    sheet = workbook["Medicines"]

    headers = {
        cell.value: cell.column
        for cell in sheet[1]
        if cell.value
    }

    new_columns = [
        "advanced_candidate_rxcuis",
        "advanced_candidate_names",
        "approximate_scores",
        "advanced_status",
        "advanced_notes"
    ]

    for name in new_columns:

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

            if not drug_id:
                continue

            generic = read(row, "generic_name")
            strength = read(row, "strength")
            form = read(row, "dosage_form")

            previous_status = read(
                row, "validation_status"
            )

            print(f"Processing {drug_id}: {generic}")

            if (
                "syrup" in form.lower()
                or "suspension" in form.lower()
            ):

                status = "Excluded Form"

                write(row, "advanced_notes",
                      "Syrup/Suspension excluded from current mapping.")

            elif previous_status == "Preliminary Match":

                status = "Previous Match Retained"

                write(row, "advanced_notes",
                      "Existing preliminary match retained.")

            elif not all([generic, strength, form]):

                status = "Incomplete Data"

            elif form.lower() == "other":

                status = "Form Clarification Required"

                write(row, "advanced_notes",
                      "Specific dosage form required.")

            else:

                try:

                    results = find_advanced_candidates(
                        client,
                        generic,
                        strength,
                        form
                    )

                    ranked = sorted(
                        results.items(),
                        key=lambda item: item[1]["score"],
                        reverse=True
                    )

                    write(
                        row,
                        "advanced_candidate_rxcuis",
                        ", ".join(
                            item[0] for item in ranked
                        )
                    )

                    write(
                        row,
                        "advanced_candidate_names",
                        " | ".join(
                            item[1]["name"]
                            for item in ranked
                        )
                    )

                    write(
                        row,
                        "approximate_scores",
                        ", ".join(
                            str(item[1]["score"])
                            for item in ranked
                        )
                    )

                    if ranked:

                        status = "Advanced Candidates Found"

                        write(
                            row,
                            "advanced_notes",
                            "Approximate results require professional review."
                        )

                    else:

                        status = "Still Unmatched"

                except (httpx.HTTPError, ValueError) as error:

                    status = "Retry Required"

                    write(
                        row,
                        "advanced_notes",
                        str(error)
                    )

            write(row, "advanced_status", status)

            stats[status] += 1

            print(f"Status: {status}")

            if row % 20 == 0:
                workbook.save(OUTPUT_FILE)

    for name in new_columns:

        cell = sheet.cell(1, headers[name])

        cell.font = Font(
            bold=True,
            color="FFFFFF"
        )

        cell.fill = PatternFill(
            fill_type="solid",
            fgColor="1F4E78"
        )

        sheet.column_dimensions[
            cell.column_letter
        ].width = 30

    workbook.save(OUTPUT_FILE)

    print("\n========== ADVANCED MAPPING SUMMARY ==========")

    for status, count in stats.items():
        print(f"{status}: {count}")

    print(f"Total Records: {sum(stats.values())}")

    print(f"\nOutput saved: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
