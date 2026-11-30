
from pathlib import Path
from collections import Counter
from time import sleep

import httpx
from openpyxl import load_workbook
from openpyxl.styles import PatternFill

from advanced_rxcui import find_advanced_candidates


BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR / "datasets" /
    "MediGuard_AI_Medicine_Dataset_V7_Cleaned.xlsx"
)

OUTPUT_FILE = (
    BASE_DIR / "datasets" /
    "MediGuard_AI_Medicine_Dataset_V8_Retried.xlsx"
)

MAX_RETRIES = 3
stats = Counter()


def main():

    # Resume previous progress if output already exists
    source_file = (
        OUTPUT_FILE if OUTPUT_FILE.exists()
        else INPUT_FILE
    )

    workbook = load_workbook(source_file)
    sheet = workbook["Medicines"]

    headers = {
        cell.value: cell.column
        for cell in sheet[1]
        if cell.value
    }

    def read(row, name):

        return str(
            sheet.cell(row, headers[name]).value or ""
        ).strip()

    def write(row, name, value):

        sheet.cell(row, headers[name], value)

    retry_rows = [
        row
        for row in range(2, min(sheet.max_row, 206) + 1)
        if read(row, "drug_id")
        and read(row, "advanced_status") == "Retry Required"
    ]

    print(f"Records requiring retry: {len(retry_rows)}")

    with httpx.Client(timeout=30.0) as client:

        for index, row in enumerate(retry_rows, start=1):

            drug_id = read(row, "drug_id")
            generic = read(row, "generic_name")
            strength = read(row, "strength")
            form = read(row, "dosage_form")

            print(
                f"\n[{index}/{len(retry_rows)}] "
                f"Processing {drug_id}"
            )

            status = "Retry Required"

            if not all([generic, strength, form]):

                status = "Incomplete Data"

                write(
                    row,
                    "advanced_notes",
                    "Required source information missing."
                )

            else:

                for attempt in range(1, MAX_RETRIES + 1):

                    try:

                        print(f"Attempt {attempt}")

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
                                "Retry successful. "
                                "Candidates require verification."
                            )

                        else:

                            status = "Still Unmatched"

                            write(
                                row,
                                "advanced_notes",
                                "Retry successful but no eligible "
                                "SCD candidate returned."
                            )

                        break

                    except (httpx.HTTPError, ValueError) as error:

                        print(f"Error: {error}")

                        write(
                            row,
                            "advanced_notes",
                            f"Attempt {attempt}: {error}"
                        )

                        if attempt < MAX_RETRIES:

                            wait_time = 5 * attempt

                            print(
                                f"Retrying after "
                                f"{wait_time} seconds..."
                            )

                            sleep(wait_time)

            write(row, "advanced_status", status)

            colors = {
                "Advanced Candidates Found": "E2F0D9",
                "Still Unmatched": "FFF2CC",
                "Retry Required": "FFC7CE",
                "Incomplete Data": "FFF2CC"
            }

            sheet.cell(
                row,
                headers["advanced_status"]
            ).fill = PatternFill(
                fill_type="solid",
                fgColor=colors.get(status, "FFFFFF")
            )

            stats[status] += 1

            print(f"Final Status: {status}")

            # Save progress after every record
            workbook.save(OUTPUT_FILE)

            sleep(1)

    workbook.save(OUTPUT_FILE)

    print("\n========== RETRY SUMMARY ==========")

    for status, count in stats.items():

        print(f"{status}: {count}")

    print(f"Retried Records: {sum(stats.values())}")

    overall = Counter()

    for row in range(2, min(sheet.max_row, 206) + 1):

        if read(row, "drug_id"):

            overall[read(row, "advanced_status")] += 1

    print("\n========== OVERALL MAPPING SUMMARY ==========")

    for status, count in overall.items():

        print(f"{status}: {count}")

    print(f"Total Records: {sum(overall.values())}")

    print(f"\nOutput saved: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
