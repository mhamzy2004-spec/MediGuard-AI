
from pathlib import Path
import argparse

from recognize_medicine import recognize_medicine
from extract_ocr import extract_text
from match_medicine import match_medicines, df

# =====================================
# HYBRID RANKING CONFIGURATION
# =====================================

VISUAL_WEIGHT = 0.40
OCR_WEIGHT = 0.60

# Experimental thresholds
MIN_HYBRID_SCORE = 85.0
MIN_BRAND_SCORE = 90.0
MIN_GENERIC_SCORE = 85.0
MIN_VISUAL_SIMILARITY = 0.75
MIN_SCORE_MARGIN = 10.0


# =====================================
# HYBRID MEDICINE RECOGNITION
# =====================================

def hybrid_recognition(image_path):

    total_medicines = len(df)

    print("\nRunning visual recognition...")

    visual_results = recognize_medicine(
        image_path,
        top_k=total_medicines
    )

    print("Running OCR extraction...")

    ocr_text, ocr_lines = extract_text(
        image_path
    )

    print("Matching OCR with medicine dataset...")

    text_results = match_medicines(
        ocr_text,
        top_k=total_medicines
    ) if ocr_text.strip() else []

    # Create lookup dictionaries
    visual_lookup = {
        item["drug_id"]: item
        for item in visual_results
    }

    text_lookup = {
        item["drug_id"]: item
        for item in text_results
    }

    hybrid_results = []

    # =====================================
    # COMBINE VISUAL AND TEXT SCORES
    # =====================================

    for drug_id, visual in visual_lookup.items():

        text = text_lookup.get(drug_id, {})

        visual_similarity = visual["similarity"]

        visual_score = max(
            0.0, visual_similarity
        ) * 100

        ocr_score = text.get(
            "matching_score", 0.0
        )

        strength_status = text.get(
            "strength_status", "UNKNOWN"
        )

        brand_score = text.get(
            "brand_score", 0.0
        )

        generic_score = text.get(
            "generic_score", 0.0
        )

        hybrid_score = (
            VISUAL_WEIGHT * visual_score
            + OCR_WEIGHT * ocr_score
        )

        # Penalize conflicting strengths
        if strength_status == "MISMATCH":
            hybrid_score *= 0.30

        hybrid_results.append({
            "drug_id": drug_id,

            "medicine_name": text.get(
                "medicine_name", "Unknown"
            ),

            "generic_name": text.get(
                "generic_name", "Unknown"
            ),

            "visual_similarity": round(
                visual_similarity, 4
            ),

            "ocr_score": round(
                ocr_score, 2
            ),

            "brand_score": brand_score,

            "generic_score": generic_score,

            "strength_status": strength_status,

            "hybrid_score": round(
                hybrid_score, 2
            ),

            "reference_image":
                visual["reference_image"]
        })

    # Rank candidates
    hybrid_results.sort(
        key=lambda item: item["hybrid_score"],
        reverse=True
    )

    if not hybrid_results:
        return {
            "status": "UNCERTAIN",
            "reason": "No medicine candidates found",
            "best_candidate": None,
            "top_candidates": [],
            "ocr_text": ocr_text,
            "average_ocr_confidence": 0.0
        }

    best = hybrid_results[0]

    # =====================================
    # COMPARE INDEPENDENT TOP CANDIDATES
    # =====================================

    visual_best = (
        visual_results[0]["drug_id"]
        if visual_results else None
    )

    text_best = (
        text_results[0]["drug_id"]
        if text_results else None
    )

    models_agree = (
        visual_best == text_best
        and visual_best == best["drug_id"]
    )

    margin = (
        best["hybrid_score"]
        - hybrid_results[1]["hybrid_score"]
        if len(hybrid_results) > 1 else 0.0
    )

    # =====================================
    # PROVISIONAL DECISION RULES
    # =====================================

    reasons = []

    if not ocr_text.strip():
        reasons.append("No readable OCR text")

    if not models_agree:
        reasons.append(
            "Visual and OCR candidates disagree"
        )

    if best["strength_status"] != "MATCH":
        reasons.append(
            "Strength not confirmed"
        )

    if best["hybrid_score"] < MIN_HYBRID_SCORE:
        reasons.append(
            "Low combined matching score"
        )

    if best["brand_score"] < MIN_BRAND_SCORE:
        reasons.append(
            "Insufficient brand evidence"
        )

    if best["generic_score"] < MIN_GENERIC_SCORE:
        reasons.append(
            "Insufficient generic name evidence"
        )

    if (
        best["visual_similarity"]
        < MIN_VISUAL_SIMILARITY
    ):
        reasons.append(
            "Insufficient visual similarity"
        )

    if margin < MIN_SCORE_MARGIN:
        reasons.append(
            "Multiple similar medicine candidates"
        )

    if reasons:
        status = "UNCERTAIN"
        reason = "; ".join(reasons)

    else:
        status = "CANDIDATE_IDENTIFIED"
        reason = (
            "Visual and textual evidence agree. "
            "Further verification required."
        )

    average_ocr_confidence = (
        sum(
            item["confidence"]
            for item in ocr_lines
        ) / len(ocr_lines)
        if ocr_lines else 0.0
    )

    return {
        "status": status,
        "reason": reason,
        "best_candidate": best,
        "top_candidates": hybrid_results[:5],
        "visual_best": visual_best,
        "ocr_best": text_best,
        "models_agree": models_agree,
        "score_margin": round(margin, 2),
        "ocr_text": ocr_text,
        "average_ocr_confidence": round(
            average_ocr_confidence, 4
        )
    }


# =====================================
# COMMAND LINE EXECUTION
# =====================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="MediGuard Hybrid Recognition"
    )

    parser.add_argument(
        "image",
        help="Path to medicine image"
    )

    args = parser.parse_args()

    image_path = Path(args.image)

    if not image_path.is_file():
        raise FileNotFoundError(image_path)

    print(
        "\n===== MEDIGUARD HYBRID RECOGNITION ====="
    )

    result = hybrid_recognition(image_path)

    print("\nEXTRACTED OCR TEXT:")
    print(result["ocr_text"])

    print("\n===== TOP 5 HYBRID CANDIDATES =====")

    for rank, candidate in enumerate(
        result["top_candidates"], 1
    ):

        print(f"\nRank {rank}")

        print(
            "Drug ID:",
            candidate["drug_id"]
        )

        print(
            "Medicine:",
            candidate["medicine_name"]
        )

        print(
            "Visual similarity:",
            candidate["visual_similarity"]
        )

        print(
            "OCR score:",
            candidate["ocr_score"]
        )

        print(
            "Strength status:",
            candidate["strength_status"]
        )

        print(
            "Hybrid score:",
            candidate["hybrid_score"]
        )

    best = result["best_candidate"]

    print("\n===== FINAL RECOGNITION RESULT =====")

    if best:

        print("Drug ID:", best["drug_id"])

        print(
            "Medicine:",
            best["medicine_name"]
        )

        print(
            "Generic name:",
            best["generic_name"]
        )

        print(
            "Visual similarity:",
            best["visual_similarity"]
        )

        print(
            "OCR matching score:",
            best["ocr_score"]
        )

        print(
            "Hybrid score:",
            best["hybrid_score"]
        )

        print(
            "Strength status:",
            best["strength_status"]
        )

        print(
            "Models agree:",
            result["models_agree"]
        )

        print(
            "Score margin:",
            result["score_margin"]
        )

    print(
        "Average OCR confidence:",
        result["average_ocr_confidence"]
    )

    print("Status:", result["status"])

    print("Reason:", result["reason"])

    print(
        "Medication verification: NOT VERIFIED"
    )

    print(
        "\n===== HYBRID RECOGNITION COMPLETE ====="
    )
