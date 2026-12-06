
import argparse
import hashlib
import importlib
import json
import sys
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageOps


# =========================================================
# PROJECT CONFIGURATION
# =========================================================

ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(ROOT / "scripts"))

from optimized.optimized_matching import (
    match_medicines_optimized
)

DIAGNOSTICS_PATH = (
    ROOT / "results" / "experiments"
    / "stage_09d1_ocr_failure_diagnosis"
    / "all_ocr_diagnostics.csv"
)

OUTPUT_ROOT = (
    ROOT / "results" / "experiments"
    / "stage_09d3f_ocr_engine_comparison"
)

DATASET_PATH = (
    ROOT.parent / "Hamza_Backend" / "datasets"
    / "MediGuard_AI_Dataset_V12.xlsx"
)

TESSERACT_PATH = Path(
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

EXPECTED_MEDICINES = 168
EXPECTED_IMAGES = 70
MISMATCH_PENALTY = 0.30

CONFIGURATIONS = []

for engine in ["paddleocr", "easyocr", "tesseract"]:
    for method in [
        "original",
        "clahe",
        "sharpen",
        "upscale_clahe"
    ]:
        CONFIGURATIONS.append({
            "configuration_id": (
                f"E{len(CONFIGURATIONS) + 1:02d}"
            ),
            "engine": engine,
            "preprocessing": method
        })

CONFIGURATIONS = CONFIGURATIONS[:6]
ENGINE_CACHE = {}


# =========================================================
# GENERAL UTILITIES
# =========================================================

def as_bool(value):
    return str(value).strip().lower() in {
        "true", "1", "yes"
    }


def sha256_file(path):
    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for block in iter(
            lambda: file.read(1024 * 1024), b""
        ):
            digest.update(block)

    return digest.hexdigest()


def save_csv(data, path):
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = path.with_suffix(".tmp")

    pd.DataFrame(data).to_csv(
        temporary_path,
        index=False,
        encoding="utf-8-sig"
    )

    temporary_path.replace(path)


def save_json(data, path):
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = path.with_suffix(".tmp")

    with open(
        temporary_path, "w", encoding="utf-8"
    ) as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False,
            allow_nan=False
        )

    temporary_path.replace(path)


def resolve_image_path(value):
    path = Path(str(value).replace("\\", "/"))

    if not path.is_absolute():
        path = ROOT / path

    return path.resolve()


# =========================================================
# LOAD EVALUATION PHOTOGRAPHS
# =========================================================

def load_photographs(mode):

    df = pd.read_csv(
        DIAGNOSTICS_PATH,
        keep_default_na=False
    )

    required = {
        "image_path",
        "expected_id",
        "expected_medicine",
        "top1_correct",
        "predicted_id"
    }

    missing = required - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    if len(df) != EXPECTED_IMAGES:
        raise ValueError(
            f"Expected 70 images, found {len(df)}"
        )

    if df["image_path"].duplicated().any():
        raise ValueError("Duplicate image paths found")

    df["previous_correct"] = (
        df["top1_correct"].apply(as_bool)
    )

    df = df.sort_values("image_path")

    if mode == "pilot":

        failed = df[~df["previous_correct"]]
        correct = df[df["previous_correct"]]

        if len(failed) != 19 or len(correct) != 51:
            raise ValueError(
                "Unexpected previous evaluation counts"
            )

        sampled_correct = correct.sample(
            n=10,
            random_state=42
        )

        df = pd.concat(
            [failed, sampled_correct],
            ignore_index=True
        )

    df = df.sort_values("image_path")

    for value in df["image_path"]:
        path = resolve_image_path(value)

        if not path.is_file():
            raise FileNotFoundError(path)

    return df.reset_index(drop=True)


# =========================================================
# REPRODUCIBILITY MANIFEST
# =========================================================

def validate_manifest(photos, output_dir, mode):

    files = [
        Path(__file__).resolve(),
        DIAGNOSTICS_PATH,
        DATASET_PATH,
        ROOT / "scripts" / "extract_ocr.py",
        ROOT / "scripts" / "optimized"
        / "optimized_matching.py"
    ]

    fingerprints = {
        str(path): sha256_file(path)
        for path in files
    }

    image_fingerprints = {
        str(row["image_path"]): sha256_file(
            resolve_image_path(row["image_path"])
        )
        for _, row in photos.iterrows()
    }

    manifest = {
        "mode": mode,
        "process_isolation": "one subprocess per engine",
        "images": len(photos),
        "configurations": CONFIGURATIONS,
        "source_fingerprints": fingerprints,
        "image_fingerprints": image_fingerprints,
        "language": "English",
        "tesseract_config": "--oem 3 --psm 11",
        "dataset_role": "Development"
    }

    manifest_path = output_dir / "run_manifest.json"

    if manifest_path.exists():

        with open(
            manifest_path, encoding="utf-8"
        ) as file:
            previous = json.load(file)

        if previous != manifest:
            raise RuntimeError(
                "Experiment inputs have changed. "
                "Do not mix results from different runs. "
                "Back up the existing output folder first."
            )

    else:
        save_json(manifest, manifest_path)


# =========================================================
# IMAGE LOADING AND PREPROCESSING
# =========================================================

def load_image(image_path):

    with Image.open(image_path) as source:

        image = ImageOps.exif_transpose(source)

        rgba = image.convert("RGBA")

        background = Image.new(
            "RGBA",
            rgba.size,
            (255, 255, 255, 255)
        )

        image = Image.alpha_composite(
            background, rgba
        ).convert("RGB")

        rgb = np.asarray(image)

    return cv2.cvtColor(
        rgb,
        cv2.COLOR_RGB2BGR
    )


def upscale(image):

    height, width = image.shape[:2]

    scale = min(
        2.0,
        2400 / max(height, width)
    )

    if scale <= 1:
        return image.copy()

    return cv2.resize(
        image,
        (
            round(width * scale),
            round(height * scale)
        ),
        interpolation=cv2.INTER_CUBIC
    )


def apply_clahe(image):

    lab = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2LAB
    )

    lightness, a, b = cv2.split(lab)

    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    )

    lightness = clahe.apply(lightness)

    merged = cv2.merge(
        (lightness, a, b)
    )

    return cv2.cvtColor(
        merged,
        cv2.COLOR_LAB2BGR
    )


def sharpen(image):

    blurred = cv2.GaussianBlur(
        image,
        (0, 0),
        1.0
    )

    return cv2.addWeighted(
        image,
        1.5,
        blurred,
        -0.5,
        0
    )


def preprocess(image, method):

    if method == "original":
        return image.copy()

    if method == "clahe":
        return apply_clahe(image)

    if method == "sharpen":
        return sharpen(image)

    if method == "upscale_clahe":
        return apply_clahe(upscale(image))

    raise ValueError(
        f"Unknown preprocessing method: {method}"
    )


# =========================================================
# OCR ENGINE INITIALIZATION
# =========================================================

def initialize_engine(engine):

    if engine in ENGINE_CACHE:
        return ENGINE_CACHE[engine]

    print(f"\nInitializing {engine}...")

    if engine == "paddleocr":

        from extract_ocr import extract_text

        instance = extract_text

    elif engine == "easyocr":

        easyocr = importlib.import_module("easyocr")

        instance = easyocr.Reader(
            ["en"],
            gpu=False,
            download_enabled=False
        )

    elif engine == "tesseract":

        pytesseract = importlib.import_module("pytesseract")

        if TESSERACT_PATH.exists():
            pytesseract.pytesseract.tesseract_cmd = (
                str(TESSERACT_PATH)
            )

        languages = pytesseract.get_languages(
            config=""
        )

        if "eng" not in languages:
            raise RuntimeError(
                "Tesseract English model unavailable"
            )

        instance = pytesseract

    else:
        raise ValueError(engine)

    ENGINE_CACHE[engine] = instance

    return instance


# =========================================================
# OCR TEXT EXTRACTION
# =========================================================

def run_ocr(engine, image_path):

    instance = initialize_engine(engine)

    text_parts = []
    confidence_values = []

    if engine == "paddleocr":

        full_text, lines = instance(
            str(image_path)
        )

        full_text = str(full_text or "").strip()

        for line in lines:

            confidence = line.get("confidence")

            if confidence is not None:

                value = float(confidence)

                if np.isfinite(value) and 0 <= value <= 1:
                    confidence_values.append(value)

        return {
            "text": full_text,
            "confidence": (
                float(np.mean(confidence_values))
                if confidence_values else None
            ),
            "text_units": len(lines),
            "confidence_unit": "line"
        }

    elif engine == "easyocr":

        results = instance.readtext(
            str(image_path),
            detail=1,
            paragraph=False,
            canvas_size=1280,
            mag_ratio=1.0,
            batch_size=1,
            workers=0
        )
        for _, text, confidence in results:

            text = str(text).strip()

            if not text:
                continue

            text_parts.append(text)

            value = float(confidence)

            if np.isfinite(value) and 0 <= value <= 1:
                confidence_values.append(value)

    elif engine == "tesseract":

        with Image.open(image_path) as image:

            results = instance.image_to_data(
                image.convert("RGB"),
                lang="eng",
                config="--oem 3 --psm 11",
                output_type=instance.Output.DICT,
                timeout=120
            )

        for text, confidence in zip(
            results["text"],
            results["conf"]
        ):

            text = str(text).strip()

            if not text:
                continue

            text_parts.append(text)

            value = float(confidence)

            if np.isfinite(value) and 0 <= value <= 100:
                confidence_values.append(
                    value / 100
                )

    return {
        "text": " ".join(text_parts),
        "confidence": (
            float(np.mean(confidence_values))
            if confidence_values else None
        ),
        "text_units": len(text_parts),
        "confidence_unit": (
            "word" if engine == "tesseract"
            else "region"
        )
    }


# =========================================================
# EXISTING MEDICINE MATCHING
# =========================================================

def rank_medicines(ocr_text):

    if not ocr_text.strip():
        return []

    candidates = match_medicines_optimized(
        ocr_text,
        top_k=EXPECTED_MEDICINES
    )

    if len(candidates) != EXPECTED_MEDICINES:
        raise ValueError(
            "Unexpected candidate count"
        )

    ids = [
        str(item["drug_id"])
        for item in candidates
    ]

    if len(set(ids)) != EXPECTED_MEDICINES:
        raise ValueError(
            "Duplicate medicine candidates"
        )

    ranked = []

    for item in candidates:

        candidate = dict(item)

        score = float(
            candidate["matching_score"]
        )

        if not np.isfinite(score) or not 0 <= score <= 100:
            raise ValueError(
                f"Invalid matching score: {score}"
            )

        if (
            candidate.get("numeric_strength_status")
            == "MISMATCH"
        ):
            score *= MISMATCH_PENALTY

        candidate["final_score"] = score

        ranked.append(candidate)

    ranked.sort(
        key=lambda item: (
            -item["final_score"],
            str(item["drug_id"])
        )
    )

    for rank, item in enumerate(ranked, start=1):
        item["rank"] = rank

    return ranked


# =========================================================
# SINGLE EVALUATION
# =========================================================

def evaluate_image(row, configuration):

    start = time.perf_counter()

    image_path = resolve_image_path(
        row["image_path"]
    )

    expected_id = str(row["expected_id"])

    record = {
        "configuration_id": configuration[
            "configuration_id"
        ],
        "engine": configuration["engine"],
        "preprocessing": configuration[
            "preprocessing"
        ],
        "image_path": str(row["image_path"]),
        "expected_id": expected_id,
        "expected_medicine": row[
            "expected_medicine"
        ],
        "previous_prediction": row[
            "predicted_id"
        ],
        "previous_correct": bool(
            row["previous_correct"]
        ),
        "predicted_id": "NO_PREDICTION",
        "predicted_medicine": "",
        "top1_correct": False,
        "top5_correct": False,
        "true_medicine_rank": None,
        "top5_ids": "",
        "ocr_text": "",
        "ocr_confidence": None,
        "confidence_unit": "",
        "text_units": 0,
        "character_count": 0,
        "expected_brand_score": None,
        "expected_generic_score": None,
        "expected_strength_status": "UNKNOWN",
        "expected_numeric_strength_status": "UNKNOWN",
        "expected_final_score": None,
        "predicted_final_score": None,
        "score_margin": None,
        "preprocessing_changed": False,
        "ocr_seconds": None,
        "execution_time_seconds": None,
        "accepted": False,
        "verified": False,
        "status": "SUCCESS",
        "error": ""
    }

    try:

        original = load_image(image_path)

        processed = preprocess(
            original,
            configuration["preprocessing"]
        )

        record["preprocessing_changed"] = (
            not np.array_equal(original, processed)
        )

        with TemporaryDirectory() as directory:

            temp_path = (
                Path(directory) / "ocr_input.png"
            )

            saved = cv2.imwrite(
                str(temp_path),
                processed
            )

            if not saved:
                raise IOError(
                    "Unable to save temporary image"
                )

            ocr_start = time.perf_counter()

            evidence = run_ocr(
                configuration["engine"],
                temp_path
            )

            record["ocr_seconds"] = (
                time.perf_counter() - ocr_start
            )

        text = evidence["text"]

        record["ocr_text"] = text
        record["ocr_confidence"] = evidence[
            "confidence"
        ]
        record["confidence_unit"] = evidence[
            "confidence_unit"
        ]
        record["text_units"] = evidence[
            "text_units"
        ]
        record["character_count"] = len(text)

        ranked = rank_medicines(text)

        if ranked:

            expected = next(
                item for item in ranked
                if str(item["drug_id"]) == expected_id
            )

            record["expected_brand_score"] = (
                expected.get("brand_score")
            )

            record["expected_generic_score"] = (
                expected.get("generic_score")
            )

            record["expected_strength_status"] = (
                expected.get(
                    "strength_status", "UNKNOWN"
                )
            )

            record[
                "expected_numeric_strength_status"
            ] = expected.get(
                "numeric_strength_status",
                "UNKNOWN"
            )

            record["expected_final_score"] = (
                expected["final_score"]
            )

        if ranked and ranked[0]["final_score"] > 0:

            best = ranked[0]

            top5 = [
                str(item["drug_id"])
                for item in ranked[:5]
                if item["final_score"] > 0
            ]

            record["predicted_id"] = str(
                best["drug_id"]
            )

            record["predicted_medicine"] = (
                best.get("medicine_name", "")
            )

            record["top1_correct"] = (
                record["predicted_id"] == expected_id
            )

            record["top5_correct"] = (
                expected_id in top5
            )

            record["top5_ids"] = "|".join(top5)

            if expected["final_score"] > 0:
                record["true_medicine_rank"] = (
                    expected["rank"]
                )

            record["predicted_final_score"] = (
                best["final_score"]
            )

            record["score_margin"] = (
                best["final_score"]
                - ranked[1]["final_score"]
            )

    except Exception as error:

        record["status"] = "ERROR"

        record["error"] = (
            f"{type(error).__name__}: {error}"
        )

    record["execution_time_seconds"] = (
        time.perf_counter() - start
    )

    return record


# =========================================================
# CHECKPOINT RECOVERY
# =========================================================

def load_checkpoint(path, photos):

    if not path.exists():
        return []

    df = pd.read_csv(
        path,
        keep_default_na=False
    )

    keys = [
        "configuration_id",
        "image_path"
    ]

    if df.duplicated(keys).any():
        raise ValueError(
            "Duplicate checkpoint records"
        )

    allowed = {
        (
            config["configuration_id"],
            str(row["image_path"])
        )
        for config in CONFIGURATIONS
        for _, row in photos.iterrows()
    }

    actual = set(
        zip(
            df["configuration_id"],
            df["image_path"]
        )
    )

    if not actual.issubset(allowed):
        raise ValueError(
            "Unexpected checkpoint records"
        )

    return df.to_dict("records")


# =========================================================
# REPORT GENERATION
# =========================================================

def generate_reports(records, photos, output_dir):

    df = pd.DataFrame(records)

    save_csv(
        df,
        output_dir / "all_evaluation_results.csv"
    )

    errors = df[df["status"] != "SUCCESS"]

    save_csv(
        errors,
        output_dir / "execution_errors.csv"
    )

    expected_count = (
        len(photos) * len(CONFIGURATIONS)
    )

    if len(df) != expected_count or not errors.empty:

        print(
            "\nEvaluation incomplete. "
            "Final accuracy reports withheld."
        )

        return

    for column in [
        "top1_correct",
        "top5_correct",
        "previous_correct"
    ]:
        df[column] = df[column].apply(as_bool)

    summaries = []

    for configuration in CONFIGURATIONS:

        config_id = configuration[
            "configuration_id"
        ]

        group = df[
            df["configuration_id"] == config_id
        ]

        if len(group) != len(photos):
            raise ValueError(
                f"Incomplete configuration: {config_id}"
            )

        recovered = (
            ~group["previous_correct"]
            & group["top1_correct"]
        )

        regressed = (
            group["previous_correct"]
            & ~group["top1_correct"]
        )

        correct = int(
            group["top1_correct"].sum()
        )

        summaries.append({
            **configuration,
            "images": len(group),
            "correct_predictions": correct,
            "incorrect_predictions": (
                len(group) - correct
            ),
            "top1_accuracy_percent": (
                100 * group["top1_correct"].mean()
            ),
            "top5_accuracy_percent": (
                100 * group["top5_correct"].mean()
            ),
            "recovered_previous_failures": int(
                recovered.sum()
            ),
            "regressed_previous_correct": int(
                regressed.sum()
            ),
            "strength_matches": int(
                (
                    group[
                        "expected_numeric_strength_status"
                    ] == "MATCH"
                ).sum()
            ),
            "no_text_cases": int(
                group["ocr_text"]
                .fillna("")
                .astype(str)
                .str.strip()
                .eq("")
                .sum()
            ),
            "no_prediction_cases": int(
                (
                    group["predicted_id"]
                    == "NO_PREDICTION"
                ).sum()
            ),
            "mean_brand_score": pd.to_numeric(
                group["expected_brand_score"],
                errors="coerce"
            ).mean(),
            "mean_generic_score": pd.to_numeric(
                group["expected_generic_score"],
                errors="coerce"
            ).mean(),
            "mean_ocr_confidence": pd.to_numeric(
                group["ocr_confidence"],
                errors="coerce"
            ).mean(),
            "mean_ocr_seconds": pd.to_numeric(
                group["ocr_seconds"],
                errors="coerce"
            ).mean(),
            "mean_execution_seconds": pd.to_numeric(
                group["execution_time_seconds"],
                errors="coerce"
            ).mean()
        })

    comparison = pd.DataFrame(summaries)

    comparison = comparison.sort_values(
        [
            "top1_accuracy_percent",
            "top5_accuracy_percent",
            "configuration_id"
        ],
        ascending=[False, False, True]
    )

    save_csv(
        comparison,
        output_dir / "ocr_engine_comparison.csv"
    )

    best = comparison.iloc[0]

    best_predictions = df[
        df["configuration_id"]
        == best["configuration_id"]
    ]

    save_csv(
        best_predictions,
        output_dir / "best_configuration_predictions.csv"
    )

    save_csv(
        best_predictions[
            ~best_predictions["top1_correct"]
        ],
        output_dir / "best_configuration_errors.csv"
    )

    save_csv(
        df[
            ~df["previous_correct"]
            & df["top1_correct"]
        ],
        output_dir / "recovered_predictions.csv"
    )

    save_csv(
        df[
            df["previous_correct"]
            & ~df["top1_correct"]
        ],
        output_dir / "regressed_predictions.csv"
    )

    # Theoretical upper bound from choosing
    # among the observed Top-1 predictions.

    oracle_correct = int(
        df.groupby("image_path")[
            "top1_correct"
        ].any().sum()
    )

    summary = {
        "images": len(photos),
        "configurations": len(CONFIGURATIONS),
        "evaluation_records": len(df),
        "execution_errors": len(errors),
        "previous_accuracy_percent": float(
            100 * photos["previous_correct"].mean()
        ),
        "best_configuration": str(
            best["configuration_id"]
        ),
        "best_engine": str(best["engine"]),
        "best_preprocessing": str(
            best["preprocessing"]
        ),
        "best_correct_predictions": int(
            best["correct_predictions"]
        ),
        "best_top1_accuracy_percent": float(
            best["top1_accuracy_percent"]
        ),
        "best_top5_accuracy_percent": float(
            best["top5_accuracy_percent"]
        ),
        "oracle_correct_images": oracle_correct,
        "oracle_top1_percent": (
            100 * oracle_correct / len(photos)
        ),
        "total_execution_seconds": float(
            pd.to_numeric(
                df["execution_time_seconds"],
                errors="raise"
            ).sum()
        ),
        "language": "English",
        "matching_algorithm_modified": False,
        "original_pipeline_modified": False,
        "custom_model_training": False,
        "automatic_acceptance_evaluated": False,
        "negative_images_evaluated": False,
        "independent_test_set": False,
        "dataset_role": "Development"
    }

    save_json(
        summary,
        output_dir / "final_summary.json"
    )

    print("\n" + "=" * 75)
    print("OCR ENGINE COMPARISON")
    print("=" * 75)

    print(
        comparison[
            [
                "configuration_id",
                "engine",
                "preprocessing",
                "correct_predictions",
                "top1_accuracy_percent",
                "top5_accuracy_percent",
                "mean_execution_seconds"
            ]
        ].to_string(index=False)
    )

    print("\nFINAL SUMMARY")

    print(
        json.dumps(summary, indent=4)
    )

    print("\nReports saved to:", output_dir)

    print("\nEVALUATION COMPLETE")


# =========================================================
# MAIN EXECUTION
# =========================================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=["full"],
        default="full"
    )

    parser.add_argument(
        "--retry-errors",
        action="store_true"
    )

    parser.add_argument(
        "--reports-only",
        action="store_true"
    )

    parser.add_argument("--worker", choices=["paddleocr", "easyocr"])
    args = parser.parse_args()

    photos = load_photographs(args.mode)

    output_dir = OUTPUT_ROOT / args.mode

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    validate_manifest(
        photos,
        output_dir,
        args.mode
    )

    checkpoint_path = (
        output_dir / "checkpoint.csv"
    )

    records = load_checkpoint(
        checkpoint_path,
        photos
    )

    if args.reports_only:

        if not records:
            raise RuntimeError(
                "No checkpoint available"
            )

        generate_reports(
            records,
            photos,
            output_dir
        )

        return

    failed_records = [
        record for record in records
        if record["status"] != "SUCCESS"
    ]

    if failed_records and not args.retry_errors:

        print(
            "Previous execution errors found. "
            "Inspect the checkpoint and use "
            "--retry-errors after fixing the cause."
        )

        raise SystemExit(1)

    if args.retry_errors:

        records = [
            record for record in records
            if record["status"] == "SUCCESS"
        ]

        if records:
            save_csv(records, checkpoint_path)
        else:
            checkpoint_path.unlink(missing_ok=True)

    completed = {
        (
            record["configuration_id"],
            record["image_path"]
        )
        for record in records
    }

    total = len(photos) * len(CONFIGURATIONS)

    print("=" * 75)
    print("STAGE 09D-3F: OCR ENGINE COMPARISON")
    print("=" * 75)

    print("Mode:", args.mode)
    print("Photographs:", len(photos))
    print("Configurations:", len(CONFIGURATIONS))
    print("Total evaluations:", total)
    print("Already completed:", len(completed))
    print("Language: English")
    print("Device: CPU")

    if args.worker is None:
        for engine in ("paddleocr", "easyocr"):
            print(f"\nStarting isolated {engine} process", flush=True)
            subprocess.run([
                sys.executable, "-u", str(Path(__file__).resolve()),
                "--mode", "full", "--worker", engine
            ], check=True)
        records = load_checkpoint(checkpoint_path, photos)
        if len(records) != total or any(r["status"] != "SUCCESS" for r in records):
            raise RuntimeError("Full evaluation incomplete")
        generate_reports(records, photos, output_dir)
        return

    for configuration in CONFIGURATIONS:

        if configuration["engine"] != args.worker:
            continue

        config_id = configuration[
            "configuration_id"
        ]

        pending = [
            row for _, row in photos.iterrows()
            if (
                config_id,
                str(row["image_path"])
            ) not in completed
        ]

        if not pending:
            continue

        initialize_engine(
            configuration["engine"]
        )

        print("\n" + "-" * 75)

        print(
            config_id,
            configuration["engine"],
            configuration["preprocessing"]
        )

        print("-" * 75)

        for row in pending:

            record = evaluate_image(
                row,
                configuration
            )

            records.append(record)

            save_csv(
                records,
                checkpoint_path
            )

            print(
                f"[{len(records)}/{total}] "
                f"{config_id} | "
                f"{record['expected_id']} | "
                f"Prediction: "
                f"{record['predicted_id']} | "
                f"Correct: "
                f"{record['top1_correct']} | "
                f"{record['execution_time_seconds']:.2f}s",
                flush=True
            )

            if record["status"] != "SUCCESS":

                print(
                    "\nERROR:",
                    record["error"]
                )

                generate_reports(
                    records,
                    photos,
                    output_dir
                )

                print(
                    "Checkpoint saved. "
                    "Execution stopped."
                )

                raise SystemExit(1)

            completed.add(
                (
                    config_id,
                    record["image_path"]
                )
            )

    print(f"Worker {args.worker} completed", flush=True)


if __name__ == "__main__":
    main()
