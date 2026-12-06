
import re

from functools import lru_cache
from pathlib import Path

from openpyxl import load_workbook


# ==========================================
# DATASET CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATASET_PATH = (
    PROJECT_ROOT
    / "Hamza_Backend"
    / "datasets"
    / "MediGuard_AI_Dataset_V12.xlsx"
)


# ==========================================
# MEDICAL ENTITY PATTERNS
# ==========================================

STRENGTH_PATTERN = re.compile(
    r"\b\d+(?:\.\d+)?\s*(?:mcg|mg|g|ml|iu|%)"
    r"(?:\s*/\s*\d+(?:\.\d+)?\s*(?:ml|mg|g))?",
    re.IGNORECASE
)

DOSAGE_PATTERN = re.compile(
    r"\b(?:take\s+)?"
    r"\d+(?:\.\d+|/\d+)?\s*"
    r"(?:tablets?|capsules?|puffs?|drops?)\b",
    re.IGNORECASE
)

FREQUENCY_PATTERN = re.compile(
    r"\b(?:"
    r"once\s+daily|"
    r"twice\s+daily|"
    r"three\s+times\s+daily|"
    r"four\s+times\s+daily|"
    r"\d+\s+times\s+(?:a\s+day|daily)|"
    r"every\s+\d+\s+hours?|"
    r"once\s+a\s+day|"
    r"twice\s+a\s+day|"
    r"once\s+weekly|"
    r"daily|"
    r"weekly|"
    r"BD|BID|TDS|TID|QID|OD|HS|PRN"
    r")\b",
    re.IGNORECASE
)

DURATION_PATTERN = re.compile(
    r"\b(?:for\s+)?\d+\s*"
    r"(?:days?|weeks?|months?)\b",
    re.IGNORECASE
)

INSTRUCTIONS_PATTERN = re.compile(
    r"\b(?:"
    r"before\s+(?:meals?|food|breakfast)|"
    r"after\s+(?:meals?|food|breakfast)|"
    r"with\s+(?:meals?|food|water)|"
    r"on\s+an\s+empty\s+stomach|"
    r"at\s+bedtime|"
    r"as\s+needed"
    r")\b",
    re.IGNORECASE
)


# ==========================================
# LOAD MEDICINE DICTIONARY
# ==========================================

@lru_cache(maxsize=1)
def load_medicine_dictionary():

    workbook = load_workbook(
        DATASET_PATH,
        read_only=True,
        data_only=True
    )

    try:

        sheet = workbook["Medicines"]

        rows = sheet.iter_rows(
            values_only=True
        )

        headers = next(rows)

        names = set()

        for row in rows:

            record = dict(zip(headers, row))

            for field in (
                "brand_name",
                "generic_name",
                "active_ingredient"
            ):

                value = record.get(field)

                if value:

                    value = str(value).strip()

                    if len(value) >= 3:
                        names.add(value)

        return tuple(
            sorted(
                names,
                key=lambda value: (
                    -len(value),
                    value.lower()
                )
            )
        )

    finally:
        workbook.close()


# ==========================================
# FIND KNOWN MEDICINE NAMES
# ==========================================

def find_medicine_names(text, medicine_names):

    matches = []

    for name in medicine_names:

        pattern = (
            r"(?<!\w)"
            + re.escape(name)
            + r"(?!\w)"
        )

        for match in re.finditer(
            pattern,
            text,
            re.IGNORECASE
        ):

            matches.append(match)

    matches.sort(
        key=lambda match: (
            match.start(),
            -len(match.group())
        )
    )

    selected = []

    for match in matches:

        overlaps = any(
            match.start() < old.end()
            and match.end() > old.start()
            for old in selected
        )

        if not overlaps:
            selected.append(match)

    return selected


# ==========================================
# EXTRACT UNAMBIGUOUS FIELD
# ==========================================

def extract_unique_field(pattern, text):

    values = list(dict.fromkeys(
        match.group().strip()
        for match in pattern.finditer(text)
    ))

    if len(values) == 1:
        return values[0]

    return None


# ==========================================
# UNKNOWN MEDICINE FALLBACK
# ==========================================

def extract_unknown_medicine_name(text):

    cleaned = re.sub(
        r"^\s*\d+\s*[.)-]\s*",
        "",
        text
    ).strip()

    cleaned = re.sub(
        r"^(?:Tab(?:let)?|Cap(?:sule)?|Syr(?:up)?)"
        r"\.?\s+",
        "",
        cleaned,
        flags=re.IGNORECASE
    )

    # Reject common non-medication headings.

    if re.match(
        r"^(?:patient|doctor|diagnosis|"
        r"address|date|weight|height|"
        r"prescription|hospital|clinic)\b",
        cleaned,
        re.IGNORECASE
    ):
        return None

    strength_match = STRENGTH_PATTERN.search(
        cleaned
    )

    if not strength_match:
        return None

    candidate = cleaned[
        :strength_match.start()
    ].strip(" :-.")

    if not re.fullmatch(
        r"[A-Za-z][A-Za-z0-9 +()'-]{1,79}",
        candidate
    ):
        return None

    # Require additional medication instructions.
    # A name and strength alone are insufficient.

    details = cleaned[strength_match.end():]

    if not (
        DOSAGE_PATTERN.search(details)
        or FREQUENCY_PATTERN.search(details)
    ):
        return None

    return candidate


# ==========================================
# PRESCRIPTION MEDICAL ENTITY EXTRACTION
# ==========================================

def extract_medication_entities(
    lines,
    medicine_names=None
):

    if medicine_names is None:

        medicine_names = (
            load_medicine_dictionary()
        )

    medicines = []
    unmatched_lines = []

    for line in lines:

        text = str(
            line.get("text", "")
        ).strip()

        confidence = float(
            line.get("confidence", 0.0)
        )

        if not text:
            continue

        matches = find_medicine_names(
            text,
            medicine_names
        )

        # Multiple medicine names in one line
        # require manual review.

        if len(matches) > 1:

            unmatched_lines.append(text)
            continue

        # CASE 1: Known medicine

        if len(matches) == 1:

            match = matches[0]

            medicine_name = match.group()

            details = text[match.end():]

            match_status = (
                "LOCAL_DICTIONARY_MATCH"
            )

        # CASE 2: Medicine outside local dictionary

        else:

            medicine_name = (
                extract_unknown_medicine_name(
                    text
                )
            )

            if medicine_name is None:

                unmatched_lines.append(text)
                continue

            strength_match = (
                STRENGTH_PATTERN.search(text)
            )

            details = text[
                strength_match.start():
            ]

            match_status = (
                "UNMATCHED_CANDIDATE"
            )

        # Extract only information available
        # in the original OCR line.

        medicine = {

            "medicine_name": medicine_name,

            "strength": extract_unique_field(
                STRENGTH_PATTERN,
                details
            ),

            "dosage": extract_unique_field(
                DOSAGE_PATTERN,
                details
            ),

            "frequency": extract_unique_field(
                FREQUENCY_PATTERN,
                details
            ),

            "duration": extract_unique_field(
                DURATION_PATTERN,
                details
            ),

            "instructions": extract_unique_field(
                INSTRUCTIONS_PATTERN,
                details
            ),

            "ocr_confidence": confidence,

            "source_text": text,

            "match_status": match_status,

            "verification_status": "pending",

            "review_required": True
        }

        # Identify missing or ambiguous fields.

        medicine["missing_fields"] = [

            field

            for field in (
                "strength",
                "dosage",
                "frequency",
                "duration"
            )

            if medicine[field] is None
        ]

        medicines.append(medicine)

    return {

        "medicines": medicines,

        "unmatched_lines": unmatched_lines,

        "entity_extraction_method":
            "dictionary_and_rule_based_ner_with_fallback"
    }
