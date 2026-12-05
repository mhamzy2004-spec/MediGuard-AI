
from pathlib import Path
import sys
import argparse
import tempfile
import time
import json

import cv2
import numpy as np
from PIL import Image, ImageOps


# ==========================================
# PATH CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parents[2]

SCRIPTS_DIR = ROOT / "scripts"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from extract_ocr import (
    extract_text,
    extract_strengths,
    extract_dosage_forms
)


# ==========================================
# CONFIGURATION
# ==========================================

AVAILABLE_METHODS = (
    "original",
    "upscale",
    "sharpen",
    "deskew"
)

MAX_IMAGE_DIMENSION = 2400

MAX_DESKEW_ANGLE = 20.0

MIN_DESKEW_ANGLE = 1.0


# ==========================================
# LOAD IMAGE
# ==========================================

def load_image(image_path):

    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    with Image.open(image_path) as image:

        image = ImageOps.exif_transpose(image)

        image = image.convert("RGBA")

        background = Image.new(
            "RGBA",
            image.size,
            (255, 255, 255, 255)
        )

        image = Image.alpha_composite(
            background,
            image
        ).convert("RGB")

        image_array = np.array(image)

    return cv2.cvtColor(
        image_array,
        cv2.COLOR_RGB2BGR
    )


# ==========================================
# UPSCALING
# ==========================================

def upscale_image(image):

    height, width = image.shape[:2]

    largest_dimension = max(height, width)

    scale = min(
        2.0,
        MAX_IMAGE_DIMENSION / largest_dimension
    )

    if scale <= 1.0:
        return image.copy()

    new_width = max(
        1,
        int(round(width * scale))
    )

    new_height = max(
        1,
        int(round(height * scale))
    )

    return cv2.resize(
        image,
        (new_width, new_height),
        interpolation=cv2.INTER_CUBIC
    )


# ==========================================
# IMAGE SHARPENING
# ==========================================

def sharpen_image(image):

    blurred = cv2.GaussianBlur(
        image,
        (0, 0),
        sigmaX=1.0
    )

    sharpened = cv2.addWeighted(
        image,
        1.5,
        blurred,
        -0.5,
        0
    )

    return sharpened


# ==========================================
# ESTIMATE ROTATION ANGLE
# ==========================================

def estimate_rotation_angle(image):

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    gray = cv2.GaussianBlur(
        gray,
        (3, 3),
        0
    )

    edges = cv2.Canny(
        gray,
        50,
        150
    )

    height, width = gray.shape

    minimum_line_length = max(
        20,
        int(width * 0.10)
    )

    lines = cv2.HoughLinesP(
        edges,
        rho=1,
        theta=np.pi / 180,
        threshold=50,
        minLineLength=minimum_line_length,
        maxLineGap=15
    )

    if lines is None:
        return 0.0

    angles = []

    for line in lines:

        x1, y1, x2, y2 = line[0]

        angle = np.degrees(
            np.arctan2(
                y2 - y1,
                x2 - x1
            )
        )

        # Normalize angle to [-90, 90).

        angle = (
            (angle + 90) % 180
        ) - 90

        if abs(angle) <= MAX_DESKEW_ANGLE:

            angles.append(angle)

    # Require several detected lines.

    if len(angles) < 3:
        return 0.0

    median_angle = float(
        np.median(angles)
    )

    # Reject inconsistent angle estimates.

    deviations = np.abs(
        np.array(angles) - median_angle
    )

    if np.median(deviations) > 5.0:
        return 0.0

    if abs(median_angle) < MIN_DESKEW_ANGLE:
        return 0.0

    return median_angle


# ==========================================
# ROTATE WITHOUT CROPPING
# ==========================================

def rotate_image(image, angle):

    height, width = image.shape[:2]

    center = (
        width / 2.0,
        height / 2.0
    )

    matrix = cv2.getRotationMatrix2D(
        center,
        angle,
        1.0
    )

    cosine = abs(matrix[0, 0])

    sine = abs(matrix[0, 1])

    new_width = int(
        np.ceil(
            height * sine + width * cosine
        )
    )

    new_height = int(
        np.ceil(
            height * cosine + width * sine
        )
    )

    matrix[0, 2] += (
        new_width / 2.0 - center[0]
    )

    matrix[1, 2] += (
        new_height / 2.0 - center[1]
    )

    rotated = cv2.warpAffine(
        image,
        matrix,
        (new_width, new_height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(255, 255, 255)
    )

    return rotated


# ==========================================
# DESKEW IMAGE
# ==========================================

def deskew_image(image):

    angle = estimate_rotation_angle(image)

    if angle == 0.0:

        return image.copy(), 0.0

    corrected = rotate_image(
        image,
        angle
    )

    return corrected, angle


# ==========================================
# APPLY PREPROCESSING METHOD
# ==========================================

def preprocess_image(image, method):

    metadata = {
        "method": method,
        "rotation_angle": 0.0
    }

    if method == "original":

        processed = image.copy()

    elif method == "upscale":

        processed = upscale_image(image)

    elif method == "sharpen":

        processed = sharpen_image(image)

    elif method == "deskew":

        processed, angle = deskew_image(
            image
        )

        metadata["rotation_angle"] = angle

    else:

        raise ValueError(
            f"Unsupported method: {method}"
        )

    metadata["original_width"] = int(
        image.shape[1]
    )

    metadata["original_height"] = int(
        image.shape[0]
    )

    metadata["processed_width"] = int(
        processed.shape[1]
    )

    metadata["processed_height"] = int(
        processed.shape[0]
    )

    return processed, metadata


# ==========================================
# OCR FOR A SINGLE METHOD
# ==========================================

def run_ocr_method(
    image_path,
    method="original"
):

    start_time = time.perf_counter()

    image = load_image(image_path)

    processed, metadata = preprocess_image(
        image,
        method
    )

    # Temporary files are automatically
    # removed after OCR execution.

    with tempfile.TemporaryDirectory() as temp:

        temp_path = (
            Path(temp) / "processed.png"
        )

        saved = cv2.imwrite(
            str(temp_path),
            processed
        )

        if not saved:

            raise RuntimeError(
                "Unable to save temporary image."
            )

        full_text, text_lines = extract_text(
            str(temp_path)
        )

    full_text = str(
        full_text or ""
    ).strip()

    text_lines = text_lines or []

    confidences = []

    for line in text_lines:

        confidence = float(
            line.get("confidence", 0.0)
        )

        if np.isfinite(confidence):

            confidences.append(confidence)

    average_confidence = (

        float(np.mean(confidences))

        if confidences

        else 0.0
    )

    strengths = extract_strengths(
        full_text
    )

    dosage_forms = extract_dosage_forms(
        full_text
    )

    result = {

        "method": method,

        "ocr_text": full_text,

        "text_lines": text_lines,

        "text_available": bool(full_text),

        "text_line_count": len(text_lines),

        "character_count": len(full_text),

        "average_ocr_confidence": round(
            average_confidence,
            4
        ),

        "extracted_strengths": list(
            strengths or []
        ),

        "extracted_dosage_forms": list(
            dosage_forms or []
        ),

        "strength_available": bool(
            strengths
        ),

        "preprocessing": metadata,

        "execution_time_seconds": round(
            time.perf_counter() - start_time,
            4
        ),

        "status": (
            "TEXT_EXTRACTED"
            if full_text
            else "NO_TEXT"
        )
    }

    return result


# ==========================================
# GENERATE OCR EVIDENCE
# ==========================================

def generate_ocr_evidence(
    image_path,
    methods=("original",)
):

    results = []

    for method in methods:

        try:

            result = run_ocr_method(
                image_path,
                method
            )

            results.append(result)

        except Exception as error:

            results.append({

                "method": method,

                "status": "ERROR",

                "ocr_text": "",

                "text_available": False,

                "error": str(error)
            })

    return results


# ==========================================
# SELECT RETRY METHODS
# ==========================================

def select_retry_methods(
    image_path,
    original_result,
    matching_uncertain=False
):

    image = load_image(image_path)

    angle = estimate_rotation_angle(image)

    retry_methods = []

    # Prioritize rotation correction when
    # a consistent rotation is detected.

    if abs(angle) >= MIN_DESKEW_ANGLE:

        retry_methods.append("deskew")

    # Retry when text or strength evidence
    # is missing, or matching is uncertain.

    insufficient_evidence = (

        not original_result.get(
            "text_available", False
        )

        or not original_result.get(
            "strength_available", False
        )

        or original_result.get(
            "average_ocr_confidence", 0.0
        ) < 0.85

        or matching_uncertain
    )

    if insufficient_evidence:

        retry_methods.append("upscale")

        retry_methods.append("sharpen")

    return tuple(
        dict.fromkeys(retry_methods)
    )


# ==========================================
# DISPLAY OCR RESULTS
# ==========================================

def print_ocr_result(result):

    print("\n" + "-" * 65)

    print(
        "METHOD:",
        result["method"].upper()
    )

    print(
        "STATUS:",
        result["status"]
    )

    if result["status"] == "ERROR":

        print(
            "ERROR:",
            result["error"]
        )

        return

    print("\nEXTRACTED TEXT:")

    print(
        result["ocr_text"]
        or "No text detected."
    )

    print(
        "\nOCR confidence:",
        result["average_ocr_confidence"]
    )

    print(
        "Detected text lines:",
        result["text_line_count"]
    )

    print(
        "Detected strengths:",
        result["extracted_strengths"]
    )

    print(
        "Detected dosage forms:",
        result["extracted_dosage_forms"]
    )

    print(
        "Rotation correction:",
        result["preprocessing"][
            "rotation_angle"
        ]
    )

    print(
        "Processed dimensions:",
        result["preprocessing"][
            "processed_width"
        ],
        "x",
        result["preprocessing"][
            "processed_height"
        ]
    )

    print(
        "Execution time:",
        result["execution_time_seconds"],
        "seconds"
    )


# ==========================================
# COMMAND-LINE TESTING
# ==========================================

def main():

    parser = argparse.ArgumentParser(

        description=(
            "MediGuard AI optimized OCR"
        )
    )

    parser.add_argument(
        "image_path",
        type=str
    )

    parser.add_argument(

        "--method",

        choices=[
            "original",
            "upscale",
            "sharpen",
            "deskew",
            "adaptive",
            "all"
        ],

        default="all"
    )

    args = parser.parse_args()

    start_time = time.perf_counter()

    print("\n" + "=" * 65)

    print(
        "MEDIGUARD AI - STAGE 07A"
    )

    print(
        "OPTIMIZED OCR PREPROCESSING"
    )

    print("=" * 65)

    print(
        "Input image:",
        args.image_path
    )

    if args.method == "all":

        results = generate_ocr_evidence(
            args.image_path,
            AVAILABLE_METHODS
        )

    elif args.method == "adaptive":

        original_result = run_ocr_method(
            args.image_path,
            "original"
        )

        retry_methods = select_retry_methods(
            args.image_path,
            original_result
        )

        results = [original_result]

        results.extend(

            generate_ocr_evidence(
                args.image_path,
                retry_methods
            )
        )

    else:

        results = generate_ocr_evidence(
            args.image_path,
            (args.method,)
        )

    for result in results:

        print_ocr_result(result)

    # Save testing results.

    output_dir = (

        ROOT / "results"

        / "experiments"

        / "stage_07a_optimized_ocr"
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    summary = {

        "image": args.image_path,

        "requested_method": args.method,

        "methods_executed": len(results),

        "successful_methods": sum(

            result["status"] != "ERROR"

            for result in results
        ),

        "failed_methods": sum(

            result["status"] == "ERROR"

            for result in results
        ),

        "total_execution_time_seconds": round(

            time.perf_counter() - start_time,

            4
        ),

        "results": results
    }

    output_path = (

        output_dir

        / f"{Path(args.image_path).stem}"
          f"_{args.method}_ocr_results.json"
    )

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

    print("OCR PREPROCESSING SUMMARY")

    print("=" * 65)

    print(
        "Methods executed:",
        summary["methods_executed"]
    )

    print(
        "Successful methods:",
        summary["successful_methods"]
    )

    print(
        "Failed methods:",
        summary["failed_methods"]
    )

    print(
        "Total execution time:",
        summary["total_execution_time_seconds"],
        "seconds"
    )

    print(
        "\nResults saved to:",
        output_path
    )

    print("\nSTAGE 07A OCR TEST COMPLETE")

    print(
        "\nNOTE: OCR evidence is not "
        "medicine identity verification."
    )


if __name__ == "__main__":

    main()
