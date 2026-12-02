
from pathlib import Path
import argparse
import re
import numpy as np

from PIL import Image, ImageOps
from paddleocr import PaddleOCR

# =====================================
# INITIALIZE PADDLEOCR
# =====================================

print("Loading PaddleOCR...")

ocr = PaddleOCR(
    use_angle_cls=True,
    lang="en",
    use_gpu=False,
    show_log=False
)

# =====================================
# IMAGE PREPARATION
# =====================================

def prepare_image(image_path):

    with Image.open(image_path) as original:

        image = ImageOps.exif_transpose(original)

        rgba = image.convert("RGBA")

        background = Image.new(
            "RGBA", rgba.size, "white"
        )

        background.alpha_composite(rgba)

        image = background.convert("RGB")

    # Convert RGB to BGR for PaddleOCR
    return np.array(image)[:, :, ::-1].copy()


# =====================================
# EXTRACT PACKAGING TEXT
# =====================================

def extract_text(image_path):

    image = prepare_image(image_path)

    result = ocr.ocr(image, cls=True)

    extracted_lines = []

    for page in result or []:

        if not page:
            continue

        for line in page:

            text = line[1][0]
            confidence = float(line[1][1])

            extracted_lines.append({
                "text": text,
                "confidence": confidence
            })

    full_text = " ".join(
        item["text"]
        for item in extracted_lines
    )

    return full_text, extracted_lines


# =====================================
# EXTRACT POSSIBLE MEDICINE STRENGTHS
# =====================================

def extract_strengths(text):

    pattern = (
        r"\b\d+(?:[.,]\d+)?\s*"
        r"(?:mcg|mg|µg|μg|ug|g|iu|units?|%)"
        r"(?!\w)"
    )

    matches = re.findall(
        pattern,
        text,
        flags=re.IGNORECASE
    )

    return list(dict.fromkeys(matches))


# =====================================
# DETECT DOSAGE FORMS
# =====================================

def extract_dosage_forms(text):

    pattern = (
        r"\b(?:tablets?|capsules?|"
        r"injections?|syrups?|"
        r"inhalers?|suspensions?|"
        r"creams?|ointments?)\b"
    )

    matches = re.findall(
        pattern,
        text,
        flags=re.IGNORECASE
    )

    return list(dict.fromkeys(
        match.lower() for match in matches
    ))


# =====================================
# COMMAND LINE EXECUTION
# =====================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="MediGuard Medicine OCR"
    )

    parser.add_argument(
        "image",
        help="Path to medicine image"
    )

    args = parser.parse_args()

    image_path = Path(args.image)

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    full_text, lines = extract_text(image_path)

    strengths = extract_strengths(full_text)

    dosage_forms = extract_dosage_forms(
        full_text
    )

    print("\n===== MEDIGUARD OCR RESULTS =====")

    print("\nInput image:", image_path)

    print("\nEXTRACTED TEXT LINES:\n")

    for item in lines:

        print(
            f"{item['text']} | "
            f"OCR confidence: "
            f"{item['confidence']:.4f}"
        )

    print("\nCOMPLETE EXTRACTED TEXT:")
    print(full_text)

    print("\nPOSSIBLE MEDICINE STRENGTHS:")
    print(strengths)

    print("\nPOSSIBLE DOSAGE FORMS:")
    print(dosage_forms)

    print("\nTotal text lines:", len(lines))

    if lines:

        average_confidence = sum(
            item["confidence"] for item in lines
        ) / len(lines)

        print(
            "Average OCR confidence:",
            round(average_confidence, 4)
        )

    else:
        print("No readable text detected.")

    print(
        "\nVerification status: "
        "UNVERIFIED - database matching required"
    )

    print("\n===== OCR EXTRACTION COMPLETE =====")
