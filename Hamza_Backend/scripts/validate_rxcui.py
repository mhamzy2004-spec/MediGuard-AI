
from pathlib import Path
from collections import Counter
import re

from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment


BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR / "datasets" /
    "MediGuard_AI_Medicine_Dataset_V5_Organized.xlsx"
)

OUTPUT_FILE = (
    BASE_DIR / "datasets" /
    "MediGuard_AI_Medicine_Dataset_V6_Validated.xlsx"
)

stats = Counter()


def normalize(text):
    text = str(text or "").lower().strip()
    text = re.sub(r"\bhcl\b", "hydrochloride", text)
    text = re.sub(r"[^a-z0-9.%]+", " ", text)
    return " ".join(text.split())


def normalize_strength(text):
    text = str(text or "").lower()
    return re.sub(r"\s+", "", text)


def check_candidate(generic, strength, form, candidate):

    issues = []

    generic = normalize(generic)
    candidate = normalize(candidate)
    form = normalize(form)

    # Ingredient text consistency
    if not generic or generic not in candidate:
        issues.append("Ingredient requires review")

    # Strength text consistency
    expected_strength = normalize_strength(strength)
    candidate_strength = normalize_strength(candidate)

    if not expected_strength or not re.search(
        r"(?<![\d.])" + re.escape(expected_strength)
        + r"(?![\d.])",
        candidate_strength
    ):
        issues.append("Strength requires review")

    # Dosage form consistency
    if "tablet" in form and "tablet" not in candidate:
        issues.append("Tablet form mismatch")

    elif "capsule" in form and "capsule" not in candidate:
        issues.append("Capsule form mismatch")

    elif "tablet" not in form and "capsule" not in form:
        issues.append("Dosage form requires manual review")

    # Release type consistency
    extended_terms = [
        "extended release",
        "sustained release",
        "controlled release"
    ]

    expected_extended = any(
        term in form for term in extended_terms
    )

    candidate_extended = any(
        term in candidate for term in extended_terms
    )

    if expected_extended != candidate_extended:
        issues.append("Extended release mismatch")

    expected_delayed = (
        "enteric coated" in form
        or "delayed release" in form
    )

    candidate_delayed = "delayed release" in candidate

    if expected_delayed != candidate_delayed:
        issues.append("Delayed release mismatch")

    return issues


def main():

    workbook = load_workbook(INPUT_FILE)
    sheet = workbook["Medicines"]

    headers = {
        cell.value: cell.column
        for cell in sheet[1]
        if cell.value
    }

    new_columns = [
        "suggested_rxcui",
        "validation_status",
        "validation_notes"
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

    for row in range(2, sheet.max_row + 1):

        drug_id = read(row, "drug_id")

        if not drug_id:
            continue

        generic = read(row, "generic_name")
        strength = read(row, "strength")
        form = read(row, "dosage_form")

        ids = [
            item.strip()
            for item in read(row, "candidate_rxcuis").split(",")
            if item.strip()
        ]

        names = [
            item.strip()
            for item in read(row, "candidate_names").split("|")
            if item.strip()
        ]

        suggested = ""
        notes = ""

        if not ids:

            status = "Unmatched"
            notes = "Improved RxNorm search required."

        elif len(ids) != len(names):

            status = "Data Error"
            notes = "Candidate IDs and names do not align."

        elif not all([generic, strength, form]):

            status = "Incomplete Data"
            notes = "Required source information missing."

        else:

            consistent_candidates = []
            review_notes = []

            for rxcui, name in zip(ids, names):

                issues = check_candidate(
                    generic,
                    strength,
                    form,
                    name
                )

                if not issues:
                    consistent_candidates.append(rxcui)

                else:
                    review_notes.append(
                        f"{rxcui}: " + "; ".join(issues)
                    )

            if len(consistent_candidates) == 1:

                suggested = consistent_candidates[0]

                status = "Preliminary Match"

                notes = (
                    "Text consistency checks passed. "
                    "Professional verification required."
                )

            elif len(consistent_candidates) > 1:

                status = "Multiple Matches"

                notes = (
                    "Multiple consistent candidates: "
                    + ", ".join(consistent_candidates)
                )

            else:

                status = "Manual Review"

                notes = " | ".join(review_notes)

        write(row, "suggested_rxcui", suggested)
        write(row, "validation_status", status)
        write(row, "validation_notes", notes)

        stats[status] += 1

        print(f"{drug_id}: {status}")

        # Status formatting
        colors = {
            "Preliminary Match": "E2F0D9",
            "Manual Review": "FFF2CC",
            "Multiple Matches": "DDEBF7",
            "Unmatched": "FCE4D6",
            "Data Error": "FFC7CE",
            "Incomplete Data": "FFF2CC"
        }

        status_cell = sheet.cell(
            row, headers["validation_status"]
        )

        status_cell.fill = PatternFill(
            fill_type="solid",
            fgColor=colors.get(status, "FFFFFF")
        )

    # Format new column headers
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

        cell.alignment = Alignment(
            horizontal="center"
        )

        sheet.column_dimensions[
            cell.column_letter
        ].width = 25

    notes_column = sheet.cell(
        1, headers["validation_notes"]
    ).column_letter

    sheet.column_dimensions[notes_column].width = 65

    workbook.save(OUTPUT_FILE)

    print("\n========== VALIDATION SUMMARY ==========")

    for status, count in stats.items():
        print(f"{status}: {count}")

    print(f"Total Records: {sum(stats.values())}")

    print(f"\nOutput saved: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
