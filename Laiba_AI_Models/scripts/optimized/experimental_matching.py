
from pathlib import Path
from decimal import Decimal
import sys
import re
import json
import argparse
import unicodedata
import time

import pandas as pd
from rapidfuzz import fuzz


# ==========================================
# PATH CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = (
    ROOT.parent
    / "Hamza_Backend"
    / "datasets"
    / "MediGuard_AI_Dataset_V12.xlsx"
)

if not DATASET_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found: {DATASET_PATH}"
    )


# ==========================================
# LOAD MEDICINE DATASET
# ==========================================

df = pd.read_excel(
    DATASET_PATH,
    sheet_name="Medicines"
).fillna("")

df.columns = (
    df.columns.astype(str)
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

if "drug_id" not in df.columns:
    raise RuntimeError(
        "Dataset must contain drug_id."
    )

if df["drug_id"].duplicated().any():
    raise RuntimeError(
        "Duplicate medicine IDs detected."
    )


# ==========================================
# CONTROLLED INGREDIENT ALIASES
# ==========================================

INGREDIENT_ALIASES = {

    "metformin hydrochloride":
        "metformin",

    "pioglitazone hydrochloride":
        "pioglitazone",

    "sitagliptin phosphate":
        "sitagliptin",

    "amlodipine besylate":
        "amlodipine",

    "bisoprolol fumarate":
        "bisoprolol",

    "salbutamol sulfate":
        "salbutamol",

    "salbutamol sulphate":
        "salbutamol",

    "pantoprazole sodium":
        "pantoprazole"
}


# ==========================================
# DOSAGE FORM PATTERNS
# ==========================================

DOSAGE_FORMS = {

    "tablet":
        r"\btablets?\b|\btabs?\b",

    "capsule":
        r"\bcapsules?\b|\bcaps?\b",

    "syrup":
        r"\bsyrups?\b",

    "suspension":
        r"\bsuspensions?\b",

    "injection":
        r"\binjections?\b|\binj\b",

    "inhaler":
        r"\binhalers?\b|\bdiskus\b",

    "cream":
        r"\bcreams?\b",

    "ointment":
        r"\bointments?\b",

    "solution":
        r"\bsolutions?\b",

    "drops":
        r"\bdrops?\b",

    "gel":
        r"\bgels?\b",

    "powder":
        r"\bpowders?\b"
}


# ==========================================
# STRENGTH PATTERNS
# ==========================================

NUMBER = r"(?:\d+(?:[.,]\d+)?|\.\d+)"

UNIT = (
    r"micrograms?|milligrams?|grams?"
    r"|mcg|mg|ug|g|iu|units?|%"
)

STRENGTH_PATTERN = re.compile(

    rf"(?<![\w.,])"
    rf"({NUMBER})"
    rf"\s*({UNIT})"
    rf"(?![a-z])",

    re.IGNORECASE
)

SHARED_UNIT_PATTERN = re.compile(

    rf"(?<![\w.,])({NUMBER})\s*[/+]\s*"
    rf"({NUMBER})\s*({UNIT})"
    rf"(?![a-z])",

    re.IGNORECASE
)

COMPLEX_STRENGTH_PATTERN = re.compile(

    rf"({NUMBER})\s*({UNIT})"
    rf"\s*(?:/|per)\s*"
    rf"(?:{NUMBER}\s*)?"
    rf"(?:ml|milliliters?|g|grams?|"
    rf"doses?|actuations?|puffs?)\b",

    re.IGNORECASE
)


# ==========================================
# GENERAL TEXT NORMALIZATION
# ==========================================

def normalize_text(text):

    text = unicodedata.normalize(
        "NFKC",
        str(text or "")
    )

    text = re.sub(
        r"([a-z])([A-Z])",
        r"\1 \2",
        text
    )

    text = re.sub(r"(?<=[A-Za-z])(?=\d)|(?<=\d)(?=[A-Za-z])", " ", text)
    text = text.lower()

    text = text.replace("µ", "u")
    text = text.replace("μ", "u")

    text = re.sub(
        r"[^a-z0-9]+",
        " ",
        text
    )

    return " ".join(text.split())


def compact_text(text):

    return normalize_text(text).replace(
        " ", ""
    )


def get_value(row, *columns):

    for column in columns:

        value = str(
            row.get(column, "")
        ).strip()

        if value and value.lower() not in (
            "nan", "none"
        ):
            return value

    return ""


# ==========================================
# BRAND NAME EXTRACTION
# ==========================================

def extract_brand_name(medicine_name):

    name = str(medicine_name).strip()

    name = re.split(
        r"\d",
        name,
        maxsplit=1
    )[0]

    name = re.split(

        r"\b(?:tablets?|capsules?|"
        r"syrups?|injections?|"
        r"inhalers?|creams?|"
        r"suspensions?|ointments?)\b",

        name,

        maxsplit=1,

        flags=re.IGNORECASE
    )[0]

    return name.strip(" -/()")


# ==========================================
# BRAND MATCHING
# ==========================================

def calculate_brand_score(
    brand_name,
    ocr_text
):

    brand = normalize_text(brand_name)

    detected = normalize_text(ocr_text)

    if not brand or not detected:
        return 0.0

    # Exact normalized phrase.

    if re.search(

        rf"(?<!\w){re.escape(brand)}(?!\w)",

        detected

    ):
        return 100.0

    expected = compact_text(brand)

    words = detected.split()

    best_score = 0.0

    window_size = len(brand.split())

    for size in range(
        1,
        window_size + 2
    ):

        for index in range(
            len(words) - size + 1
        ):

            candidate = "".join(
                words[index:index + size]
            )

            if not candidate:
                continue

            length_ratio = (

                min(len(expected), len(candidate))

                / max(len(expected), len(candidate))
            )

            if length_ratio < 0.70:
                continue

            score = fuzz.ratio(
                expected,
                candidate
            )

            best_score = max(
                best_score,
                score
            )

    return round(best_score, 4)


# ==========================================
# INGREDIENT NORMALIZATION
# ==========================================

def normalize_ingredient(ingredient):

    ingredient = normalize_text(
        ingredient
    )

    return INGREDIENT_ALIASES.get(
        ingredient,
        ingredient
    )


def split_ingredients(generic_name):

    parts = re.split(

        r"\+|;|/|\band\b",

        str(generic_name),

        flags=re.IGNORECASE
    )

    ingredients = []

    for part in parts:

        normalized = normalize_ingredient(
            part
        )

        if normalized:

            ingredients.append(normalized)

    return list(
        dict.fromkeys(ingredients)
    )


# ==========================================
# INGREDIENT MATCHING
# ==========================================

def calculate_ingredient_score(
    ingredient,
    ocr_text
):

    ingredient = normalize_ingredient(
        ingredient
    )

    detected = normalize_text(ocr_text)

    if not ingredient or not detected:
        return 0.0

    if re.search(

        rf"(?<!\w)"
        rf"{re.escape(ingredient)}"
        rf"(?!\w)",

        detected

    ):
        return 100.0

    expected = compact_text(ingredient)

    words = detected.split()

    expected_word_count = len(
        ingredient.split()
    )

    best_score = 0.0

    for size in range(
        1,
        expected_word_count + 3
    ):

        for index in range(
            len(words) - size + 1
        ):

            candidate = "".join(
                words[index:index + size]
            )

            if not candidate:
                continue

            length_ratio = (

                min(len(expected), len(candidate))

                / max(len(expected), len(candidate))
            )

            if length_ratio < 0.75:
                continue

            score = fuzz.ratio(
                expected,
                candidate
            )

            best_score = max(
                best_score,
                score
            )

    return round(best_score, 4)


def calculate_generic_score(
    generic_name,
    ocr_text
):

    ingredients = split_ingredients(
        generic_name
    )

    if not ingredients:

        return {

            "generic_score": 0.0,

            "ingredient_scores": [],

            "all_ingredients_detected": False
        }

    ingredient_scores = []

    for ingredient in ingredients:

        score = calculate_ingredient_score(
            ingredient,
            ocr_text
        )

        ingredient_scores.append({

            "ingredient": ingredient,

            "score": score
        })

    # A combination medicine must not
    # receive a high score merely because
    # one ingredient was detected.

    generic_score = min(

        item["score"]

        for item in ingredient_scores
    )

    return {

        "generic_score": round(
            generic_score, 4
        ),

        "ingredient_scores":
            ingredient_scores,

        "all_ingredients_detected": all(

            item["score"] >= 85

            for item in ingredient_scores
        )
    }


# ==========================================
# NORMALIZE STRENGTH TEXT
# ==========================================

def normalize_strength_text(text):

    text = unicodedata.normalize(
        "NFKC",
        str(text or "")
    ).lower()

    text = text.replace("µ", "u")
    text = text.replace("μ", "u")

    text = re.sub(r"(?<=[a-z])\.{2,}(?=\d)", " ", text)

    # Separate OCR-joined letters and numbers.
    # Example: Micardis40mg.

    text = re.sub(

        r"(?<=[a-z])(?=\d)",

        " ",

        text
    )

    return text


# ==========================================
# NORMALIZE STRENGTH UNITS
# ==========================================

def normalize_strength(number, unit):

    number = str(number)

    unit = str(unit).lower()

    # Commas may represent decimal points
    # or thousands separators.
    # Do not silently guess.

    if "," in number:
        raise ValueError(
            "Ambiguous comma in strength."
        )

    value = Decimal(number)

    if value <= 0:
        raise ValueError(
            "Invalid medicine strength."
        )

    if unit in (
        "g", "gram", "grams"
    ):

        value *= Decimal("1000")

        unit = "mg"

    elif unit in (

        "mcg", "ug",

        "microgram", "micrograms"
    ):

        value /= Decimal("1000")

        unit = "mg"

    elif unit in (
        "milligram", "milligrams"
    ):

        unit = "mg"

    elif unit in (
        "iu",
    ):

        # Keep IU separate from mass.
        # No conversion to mg is performed.

        unit = "iu"

    elif unit in ("unit", "units"):
        unit = "unit"

    normalized_value = format(
        value.normalize(),
        "f"
    )

    return f"{normalized_value} {unit}"


# ==========================================
# IMPROVED STRENGTH EXTRACTION
# ==========================================

def extract_normalized_strengths(text):

    text = normalize_strength_text(text)

    strengths = []

    ambiguous = []

    shared_spans = []

    complex_expression = bool(

        COMPLEX_STRENGTH_PATTERN.search(
            text
        )
    )

    # Detect punctuation ambiguity.
    # Example: 40.mg.
    # Preserve it for review rather than
    # automatically assuming 40 mg.

    suspicious_pattern = (

        rf"\d+\s*[.,]\s*"

        rf"(?:{UNIT})(?![a-z])"
    )

    if re.search(
        suspicious_pattern,
        text
    ):

        ambiguous.append(
            "Ambiguous strength punctuation"
        )

    # Detect shared-unit combinations.
    # Example: 50/500 mg.

    for match in SHARED_UNIT_PATTERN.finditer(
        text
    ):

        first, second, unit = match.groups()

        shared_spans.append(
            match.span()
        )

        for number in (first, second):

            try:

                strengths.append(

                    normalize_strength(
                        number,
                        unit
                    )
                )

            except ValueError as error:

                ambiguous.append(str(error))

    # Detect individual strengths.

    for match in STRENGTH_PATTERN.finditer(
        text
    ):

        inside_shared_expression = any(

            start <= match.start() < end

            for start, end in shared_spans
        )

        if inside_shared_expression:
            continue

        number, unit = match.groups()

        try:

            strengths.append(

                normalize_strength(
                    number,
                    unit
                )
            )

        except ValueError as error:

            ambiguous.append(str(error))

    return {

        "strengths": sorted(
            set(strengths)
        ),

        "shared_unit_combination":
            bool(shared_spans),

        "complex_expression":
            complex_expression,

        "ambiguous":
            bool(ambiguous),

        "ambiguity_reasons":
            list(dict.fromkeys(ambiguous))
    }


# ==========================================
# STRENGTH COMPARISON
# ==========================================

def compare_strengths(
    expected_strength,
    medicine_name,
    generic_name,
    ocr_text
):

    expected = extract_normalized_strengths(
        expected_strength
    )

    name_strength = extract_normalized_strengths(
        medicine_name
    )

    detected = extract_normalized_strengths(
        ocr_text
    )

    expected_set = set(
        expected["strengths"]
    )

    name_set = set(
        name_strength["strengths"]
    )

    detected_set = set(
        detected["strengths"]
    )

    dataset_conflict = bool(

        expected_set

        and name_set

        and expected_set != name_set
    )

    if not expected_set:

        expected_set = name_set

    combination_medicine = (

        len(split_ingredients(generic_name)) > 1

        or len(expected_set) > 1

        or expected["shared_unit_combination"]

        or name_strength[
            "shared_unit_combination"
        ]
    )

    if not expected_set or not detected_set:

        numeric_status = "UNKNOWN"

    elif expected_set == detected_set:

        numeric_status = "MATCH"

    elif expected_set.isdisjoint(
        detected_set
    ):

        numeric_status = "MISMATCH"

    else:

        numeric_status = "PARTIAL"

    review_reasons = []

    if combination_medicine:

        review_reasons.append(

            "Ingredient-strength association "
            "requires review"
        )

    if (

        expected["complex_expression"]

        or name_strength["complex_expression"]

        or detected["complex_expression"]
    ):

        review_reasons.append(

            "Complex strength expression "
            "requires review"
        )

    if (

        expected["ambiguous"]

        or name_strength["ambiguous"]

        or detected["ambiguous"]
    ):

        review_reasons.append(

            "Ambiguous strength expression"
        )

    if dataset_conflict:

        review_reasons.append(

            "Dataset strength conflicts "
            "with medicine name"
        )

    status = numeric_status

    if review_reasons:

        status = "REVIEW_REQUIRED"

    return {

        "strength_status": status,

        "numeric_strength_status":
            numeric_status,

        "strength_score":

            100.0

            if numeric_status == "MATCH"

            else 0.0,

        "expected_strengths":
            sorted(expected_set),

        "detected_strengths":
            sorted(detected_set),

        "combination_medicine":
            combination_medicine,

        "review_required":
            bool(review_reasons),

        "review_reasons":
            review_reasons
    }


# ==========================================
# DOSAGE FORM MATCHING
# ==========================================

def extract_forms(text):

    text = normalize_text(text)

    forms = []

    for form, pattern in DOSAGE_FORMS.items():

        if re.search(pattern, text):

            forms.append(form)

    return sorted(set(forms))


def compare_dosage_forms(
    medicine_name,
    expected_form,
    ocr_text
):

    expected = set(

        extract_forms(

            f"{medicine_name} "
            f"{expected_form}"
        )
    )

    detected = set(
        extract_forms(ocr_text)
    )

    if not expected or not detected:

        status = "UNKNOWN"

    elif expected == detected:

        status = "MATCH"

    elif expected.isdisjoint(detected):

        status = "MISMATCH"

    else:

        status = "AMBIGUOUS"

    return {

        "dosage_form_status": status,

        "expected_dosage_forms":
            sorted(expected),

        "detected_dosage_forms":
            sorted(detected)
    }


# ==========================================
# RELEASE TYPE CONSISTENCY
# ==========================================

def extract_release_types(text):

    text = normalize_text(text)

    patterns = {

        "modified_release":

            r"\b(?:mr|modified release)\b",

        "extended_release":

            r"\b(?:xr|er|xl|"
            r"extended release)\b",

        "sustained_release":

            r"\b(?:sr|sustained release)\b",

        "controlled_release":

            r"\b(?:cr|controlled release)\b",

        "enteric_coated":

            r"\b(?:ec|enteric coated)\b",

        "delayed_release":

            r"\b(?:dr|delayed release)\b"
    }

    return {

        name

        for name, pattern in patterns.items()

        if re.search(pattern, text)
    }


def compare_release_types(
    medicine_name,
    ocr_text
):

    expected = extract_release_types(
        medicine_name
    )

    detected = extract_release_types(
        ocr_text
    )

    if not expected and not detected:

        status = "NOT_SPECIFIED"

    elif expected == detected:

        status = "MATCH"

    elif expected and not detected:

        status = "UNKNOWN"

    else:

        status = "REVIEW_REQUIRED"

    return {

        "release_status": status,

        "expected_release_types":
            sorted(expected),

        "detected_release_types":
            sorted(detected)
    }


# ==========================================
# MATCH INDIVIDUAL MEDICINE
# ==========================================

def match_single_medicine(
    row,
    ocr_text
):

    drug_id = get_value(
        row,
        "drug_id"
    )

    medicine_name = get_value(

        row,

        "medicine_name",

        "product_name",

        "brand_name"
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

    dosage_form = get_value(

        row,

        "dosage_form",

        "form"
    )

    brand_name = extract_brand_name(
        medicine_name
    )

    brand_score = calculate_brand_score(

        brand_name,

        ocr_text
    )

    generic_result = calculate_generic_score(

        generic_name,

        ocr_text
    )

    strength_result = compare_strengths(

        strength,

        medicine_name,

        generic_name,

        ocr_text
    )

    form_result = compare_dosage_forms(

        medicine_name,

        dosage_form,

        ocr_text
    )

    release_result = compare_release_types(

        medicine_name,

        ocr_text
    )

    generic_score = generic_result[
        "generic_score"
    ]

    strength_score = strength_result[
        "strength_score"
    ]

    # Retain original OCR weights
    # for comparability.

    matching_score = (

        0.60 * brand_score

        + 0.20 * generic_score

        + 0.20 * strength_score
    )

    if strength_result[
        "numeric_strength_status"
    ] == "MISMATCH":

        matching_score *= 0.40

    review_reasons = list(

        strength_result["review_reasons"]
    )

    if form_result[
        "dosage_form_status"
    ] in ("MISMATCH", "AMBIGUOUS"):

        review_reasons.append(
            "Dosage form inconsistency"
        )

    if release_result[
        "release_status"
    ] in ("UNKNOWN", "REVIEW_REQUIRED"):

        review_reasons.append(
            "Release type requires review"
        )

    return {

        "drug_id": drug_id,

        "medicine_name": medicine_name,

        "brand_name": brand_name,

        "generic_name": generic_name,

        "strength": strength,

        "dosage_form": dosage_form,

        "brand_score": brand_score,

        "generic_score": generic_score,

        "strength_score": strength_score,

        "matching_score": round(
            matching_score,
            4
        ),

        **generic_result,

        **strength_result,

        **form_result,

        **release_result,

        "review_required":
            bool(review_reasons),

        "review_reasons":
            review_reasons
    }


# ==========================================
# MATCH ALL MEDICINES
# ==========================================

def match_medicines_optimized(
    ocr_text,
    top_k=5
):

    if not str(ocr_text or "").strip():

        return []

    results = []

    for _, row in df.iterrows():

        candidate = match_single_medicine(

            row,

            ocr_text
        )

        results.append(candidate)

    results.sort(

        key=lambda item: (

            -item["matching_score"],

            item["drug_id"]
        )
    )

    for rank, candidate in enumerate(
        results,
        start=1
    ):

        candidate["rank"] = rank

    return results[:top_k]


# ==========================================
# DISPLAY RESULTS
# ==========================================

def print_candidates(candidates):

    if not candidates:

        print("No matching candidates.")

        return

    for candidate in candidates:

        print("\n" + "-" * 65)

        print(

            f"Rank {candidate['rank']} | "

            f"{candidate['drug_id']}"
        )

        print(
            "Medicine:",
            candidate["medicine_name"]
        )

        print(
            "Generic:",
            candidate["generic_name"]
        )

        print(
            "Brand score:",
            candidate["brand_score"]
        )

        print(
            "Generic score:",
            candidate["generic_score"]
        )

        print(
            "Strength status:",
            candidate["strength_status"]
        )

        print(
            "Numeric strength status:",
            candidate["numeric_strength_status"]
        )

        print(
            "Expected strengths:",
            candidate["expected_strengths"]
        )

        print(
            "Detected strengths:",
            candidate["detected_strengths"]
        )

        print(
            "Dosage form status:",
            candidate["dosage_form_status"]
        )

        print(
            "Release status:",
            candidate["release_status"]
        )

        print(
            "Matching score:",
            candidate["matching_score"]
        )

        print(
            "Review required:",
            candidate["review_required"]
        )

        if candidate["review_reasons"]:

            print(

                "Review reasons:",

                candidate["review_reasons"]
            )


# ==========================================
# COMMAND-LINE TESTING
# ==========================================

def main():

    parser = argparse.ArgumentParser(

        description=(
            "MediGuard AI optimized matching"
        )
    )

    group = parser.add_mutually_exclusive_group(
        required=True
    )

    group.add_argument(
        "--text",
        type=str
    )

    group.add_argument(
        "--image",
        type=str
    )

    parser.add_argument(

        "--method",

        choices=[
            "original",
            "upscale",
            "sharpen",
            "deskew"
        ],

        default="original"
    )

    parser.add_argument(
        "--top-k",
        type=int,
        default=5
    )

    args = parser.parse_args()

    if args.top_k < 1:

        parser.error(
            "--top-k must be positive."
        )

    start_time = time.perf_counter()

    print("\n" + "=" * 65)

    print(
        "MEDIGUARD AI - STAGE 07B"
    )

    print(
        "OPTIMIZED MEDICINE MATCHING"
    )

    print("=" * 65)

    print(
        "Dataset medicines:",
        len(df)
    )

    if args.text is not None:

        ocr_text = args.text

        source = "manual_text"

    else:

        from optimized_ocr import (
            run_ocr_method
        )

        ocr_result = run_ocr_method(

            args.image,

            args.method
        )

        ocr_text = ocr_result[
            "ocr_text"
        ]

        source = args.image

    print("\nOCR TEXT:")

    print(ocr_text)

    print("\nNORMALIZED STRENGTH EVIDENCE:")

    print(

        json.dumps(

            extract_normalized_strengths(
                ocr_text
            ),

            indent=4
        )
    )

    candidates = match_medicines_optimized(

        ocr_text,

        top_k=args.top_k
    )

    print_candidates(candidates)

    output_dir = (

        ROOT / "results"

        / "experiments"

        / "stage_07b_optimized_matching"
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    if args.image:

        filename = (

            f"{Path(args.image).stem}"

            f"_{args.method}_matching.json"
        )

    else:

        filename = "manual_text_matching.json"

    output_path = output_dir / filename

    summary = {

        "source": source,

        "ocr_text": ocr_text,

        "dataset_medicines": len(df),

        "top_candidates": candidates,

        "execution_time_seconds": round(

            time.perf_counter() - start_time,

            4
        ),

        "status": "UNVERIFIED"
    }

    with open(

        output_path,

        "w",

        encoding="utf-8"

    ) as file:

        json.dump(

            summary,

            file,

            indent=4,

            ensure_ascii=False,

            default=str
        )

    print("\n" + "=" * 65)

    print("MATCHING SUMMARY")

    print("=" * 65)

    if candidates:

        best = candidates[0]

        print(
            "Best candidate:",
            best["drug_id"]
        )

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
            "Review required:",
            best["review_required"]
        )

    print(
        "Execution time:",
        summary["execution_time_seconds"],
        "seconds"
    )

    print(
        "Results saved to:",
        output_path
    )

    print("\nSTAGE 07B MATCHING TEST COMPLETE")

    print(

        "NOTE: Ranked candidates are "

        "not verified medicine identities."
    )


if __name__ == "__main__":

    main()
