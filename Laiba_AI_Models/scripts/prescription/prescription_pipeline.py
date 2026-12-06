
import argparse
import json

from .prescription_ocr import (
    extract_prescription_text
)

from .prescription_ner import (
    extract_medication_entities
)


def extract_prescription(image_path):

    ocr_result = extract_prescription_text(
        image_path
    )

    ner_result = extract_medication_entities(
        ocr_result["lines"]
    )

    medicines = ner_result["medicines"]

    if not ocr_result["raw_text"]:

        status = "NO_TEXT"

    elif not medicines:

        status = "NO_MEDICINE_ENTITIES"

    else:

        status = "REVIEW_REQUIRED"

    return {
        "status": status,
        "raw_text": ocr_result["raw_text"],
        "ocr_lines": ocr_result["lines"],
        "average_ocr_confidence":
            ocr_result["average_confidence"],
        "medicines": medicines,
        "medicine_count": len(medicines),
        "unmatched_lines":
            ner_result["unmatched_lines"],
        "ocr_engine":
            ocr_result["ocr_engine"],
        "preprocessing_method":
            ocr_result["preprocessing_method"],
        "ner_method":
            ner_result["entity_extraction_method"],
        "model_version": "RX-PROTOTYPE-V1",
        "verified": False,
        "review_required": True,
        "message": (
            "Review all extracted fields against "
            "the original prescription. "
            "This result is not clinically verified."
        )
    }


def main():

    parser = argparse.ArgumentParser(
        description=(
            "MediGuard Prescription OCR "
            "and NER Prototype"
        )
    )

    parser.add_argument("image_path")

    args = parser.parse_args()

    result = extract_prescription(
        args.image_path
    )

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        )
    )


if __name__ == "__main__":
    main()
