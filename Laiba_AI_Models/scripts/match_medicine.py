
from pathlib import Path
import argparse
import re
import unicodedata

import pandas as pd
from rapidfuzz import fuzz

from extract_ocr import extract_text, extract_strengths

# =====================================
# PATH CONFIGURATION
# =====================================

ROOT = Path(__file__).resolve().parents[2]

DATASET_DIR = ROOT / "Hamza_Backend" / "datasets"

# Read the same Excel filename used by validation
validation_script = (
    ROOT / "Laiba_AI_Models"
    / "scripts" / "validate_dataset.py"
)

import ast

tree = ast.parse(
    validation_script.read_text(encoding="utf-8-sig")
)

excel_names = [
    node.value
    for node in ast.walk(tree)
    if isinstance(node, ast.Constant)
    and isinstance(node.value, str)
    and node.value.lower().endswith(".xlsx")
]

if len(set(excel_names)) != 1:
    raise ValueError(
        "Set EXCEL_PATH manually to your dataset file."
    )

EXCEL_PATH = DATASET_DIR / excel_names[0]

# =====================================
# LOAD MEDICINE DATASET
# =====================================

df = pd.read_excel(
    EXCEL_PATH,
    sheet_name="Medicines"
).fillna("")

df.columns = (
    df.columns.str.strip().str.lower()
)

print("Dataset:", EXCEL_PATH.name)
print("Total medicines:", len(df))

# =====================================
# TEXT NORMALIZATION
# =====================================

def normalize_text(text):

    text = unicodedata.normalize(
        "NFKC", str(text)
    )

    # Separate joined words
    # Example: GlucophageTablets
    text = re.sub(
        r"([a-z])([A-Z])",
        r"\1 \2",
        text
    )

    text = text.lower()

    text = re.sub(
        r"[^a-z0-9\s]", " ", text
    )

    return " ".join(text.split())


def compact_text(text):

    return normalize_text(text).replace(" ", "")


def get_value(row, *columns):

    for column in columns:

        value = str(row.get(column, "")).strip()

        if value:
            return value

    return ""


# =====================================
# BRAND NAME EXTRACTION
# =====================================

def get_brand_name(medicine_name):

    brand = re.split(
        r"\d",
        medicine_name,
        maxsplit=1
    )[0]

    brand = re.sub(
        r"\b(tablets?|capsules?|"
        r"injections?|syrups?|inhalers?)\b",
        "",
        brand,
        flags=re.IGNORECASE
    )

    return brand.strip()


# =====================================
# STRENGTH NORMALIZATION
# =====================================

def normalize_strength(value):

    value = str(value).lower()

    value = value.replace("µg", "mcg")
    value = value.replace("μg", "mcg")

    value = re.sub(r"\s+", "", value)

    return value


# =====================================
# MATCH OCR WITH MEDICINE DATASET
# =====================================

def match_medicines(ocr_text, top_k=5):

    normalized_ocr = normalize_text(ocr_text)

    compact_ocr = compact_text(ocr_text)

    ocr_strengths = {
        normalize_strength(s)
        for s in extract_strengths(ocr_text)
    }

    results = []

    for _, row in df.iterrows():

        drug_id = get_value(row, "drug_id")

        medicine_name = get_value(
            row,
            "medicine_name",
            "brand_name",
            "product_name"
        )

        generic_name = get_value(
            row,
            "generic_name",
            "generic",
            "active_ingredient"
        )

        strength = get_value(
            row,
            "strength",
            "dosage_strength"
        )

        if not medicine_name:
            continue

        brand_name = get_value(
            row, "brand_name"
        ) or get_brand_name(medicine_name)

        normalized_brand = normalize_text(
            brand_name
        )

        normalized_generic = normalize_text(
            generic_name
        )

        # Brand name matching
        brand_score = 0.0

        if normalized_brand:

            brand_score = fuzz.partial_ratio(
                normalized_brand,
                normalized_ocr
            )

            if compact_text(brand_name) in compact_ocr:
                brand_score = 100.0

        # Generic name matching
        generic_score = 0.0

        if normalized_generic:

            generic_score = fuzz.partial_ratio(
                normalized_generic,
                normalized_ocr
            )

        # Compare possible strengths
        expected_strengths = {
            normalize_strength(s)
            for s in extract_strengths(
                medicine_name + " " + strength
            )
        }

        if expected_strengths and ocr_strengths:

            if expected_strengths == ocr_strengths:

                strength_status = "MATCH"
                strength_score = 100.0

            elif expected_strengths.isdisjoint(
                ocr_strengths
            ):

                strength_status = "MISMATCH"
                strength_score = 0.0

            else:

                strength_status = "PARTIAL"
                strength_score = 0.0

        else:

            strength_status = "UNKNOWN"
            strength_score = 0.0

        # Experimental ranking weights
        final_score = (
            0.60 * brand_score
            + 0.20 * generic_score
            + 0.20 * strength_score
        )

        # Penalize conflicting strengths
        if strength_status == "MISMATCH":
            final_score *= 0.40

        results.append({
            "drug_id": drug_id,
            "medicine_name": medicine_name,
            "generic_name": generic_name,
            "strength": strength,
            "brand_score": round(brand_score, 2),
            "generic_score": round(generic_score, 2),
            "strength_status": strength_status,
            "matching_score": round(final_score, 2)
        })

    results.sort(
        key=lambda x: x["matching_score"],
        reverse=True
    )

    return results[:top_k]


# =====================================
# COMMAND LINE EXECUTION
# =====================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "image",
        help="Path to medicine image"
    )

    args = parser.parse_args()

    image_path = Path(args.image)

    if not image_path.is_file():
        raise FileNotFoundError(image_path)

    print("\n===== MEDIGUARD OCR MATCHING =====")

    ocr_text, lines = extract_text(image_path)

    print("\nEXTRACTED OCR TEXT:")
    print(ocr_text)

    if not ocr_text.strip():

        print("No readable text detected.")
        print("Status: UNCERTAIN")

        raise SystemExit(0)

    results = match_medicines(ocr_text)

    print("\n===== TOP 5 MEDICINE CANDIDATES =====")

    for rank, result in enumerate(results, 1):

        print(f"\nRank {rank}")

        print("Drug ID:", result["drug_id"])

        print(
            "Medicine:",
            result["medicine_name"]
        )

        print(
            "Generic:",
            result["generic_name"]
        )

        print(
            "Brand score:",
            result["brand_score"]
        )

        print(
            "Generic score:",
            result["generic_score"]
        )

        print(
            "Strength status:",
            result["strength_status"]
        )

        print(
            "Matching score:",
            result["matching_score"]
        )

    if results:

        best = results[0]

        print("\n===== BEST OCR CANDIDATE =====")

        print("Drug ID:", best["drug_id"])

        print(
            "Medicine:",
            best["medicine_name"]
        )

        print(
            "Matching score:",
            best["matching_score"]
        )

        print(
            "Strength status:",
            best["strength_status"]
        )

    print(
        "\nVerification status: "
        "UNVERIFIED - hybrid matching required"
    )

    print("\n===== OCR MATCHING COMPLETE =====")
