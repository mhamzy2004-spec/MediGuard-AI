
import argparse
import gc
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

import torch
import torch.nn.functional as F

from PIL import Image, ImageOps
from transformers import AutoImageProcessor, AutoModel

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

import stage_09c1_visual_model_comparison as cnn


# ==================================================
# 1. CONFIGURATION
# ==================================================

ROOT = Path(__file__).resolve().parents[2]

MODEL_NAME = "facebook/dinov2-small"
MODEL_KEY = "dinov2_small"

FEATURE_DIMENSION = 384
IMAGE_SIZE = 224

DEVICE = torch.device("cpu")

OUTPUT_ROOT = (
    ROOT
    / "results"
    / "experiments"
    / "stage_09c2_dinov2_evaluation"
)

CNN_OUTPUT_ROOT = (
    ROOT
    / "results"
    / "experiments"
    / "stage_09c1_visual_model_comparison"
)

torch.manual_seed(42)

cnn.MODELS[MODEL_KEY] = {
    "image_size": IMAGE_SIZE,
    "feature_dimension": FEATURE_DIMENSION
}


# ==================================================
# 2. LABEL NORMALIZATION
# ==================================================

def normalize_expected_id(value):

    if pd.isna(value):
        return ""

    value = str(value).strip()

    if value.lower() in {
        "nan",
        "none",
        "<na>",
        "null"
    }:
        return ""

    return value


def normalize_alignment(data):

    columns = [
        "image_path",
        "category",
        "expected_id"
    ]

    normalized = data[columns].copy()

    normalized["image_path"] = (
        normalized["image_path"]
        .astype(str)
    )

    normalized["category"] = (
        normalized["category"]
        .astype(str)
    )

    normalized["expected_id"] = (
        normalized["expected_id"]
        .map(normalize_expected_id)
    )

    known = (
        normalized["category"]
        == "known_medicines"
    )

    if (
        normalized.loc[known, "expected_id"]
        == ""
    ).any():

        raise ValueError(
            "A known medicine has a missing ID."
        )

    if (
        normalized.loc[~known, "expected_id"]
        != ""
    ).any():

        raise ValueError(
            "Unexpected medicine ID in negative samples."
        )

    return (
        normalized
        .sort_values("image_path")
        .reset_index(drop=True)
    )


def safe_bool(value):

    if pd.isna(value):
        return False

    return str(value).strip().lower() in {
        "true",
        "1",
        "1.0",
        "yes"
    }


# ==================================================
# 3. LOAD PRETRAINED DINOV2
# ==================================================

def load_dinov2():

    print("\nLoading pretrained DINOv2 Small...")

    processor = AutoImageProcessor.from_pretrained(
        MODEL_NAME
    )

    model = AutoModel.from_pretrained(
        MODEL_NAME
    )

    model = model.to(DEVICE)

    model.eval()

    for parameter in model.parameters():
        parameter.requires_grad = False

    if model.config.hidden_size != FEATURE_DIMENSION:

        raise ValueError(
            "Unexpected DINOv2 feature dimension."
        )

    print("DINOv2 loaded successfully.")

    print(
        f"Feature dimension: "
        f"{model.config.hidden_size}"
    )

    return processor, model


# ==================================================
# 4. LOAD IDENTICAL CNN EVALUATION DATA
# ==================================================

def load_experiment_data(mode):

    dataset = cnn.load_medicine_dataset()

    reference = cnn.load_reference_images(
        dataset
    )

    development = cnn.load_development_images(
        reference
    )

    cnn_folder = CNN_OUTPUT_ROOT / mode

    reference_manifest = (
        cnn_folder / "reference_manifest.csv"
    )

    development_manifest = (
        cnn_folder / "development_manifest.csv"
    )

    if not reference_manifest.exists():
        raise FileNotFoundError(reference_manifest)

    if not development_manifest.exists():
        raise FileNotFoundError(development_manifest)

    previous_reference = pd.read_csv(
        reference_manifest
    )

    previous_development = pd.read_csv(
        development_manifest,
        keep_default_na=False
    )

    reference_columns = [
        "drug_id",
        "image_path",
        "sha256"
    ]

    current_reference = (
        reference[reference_columns]
        .reset_index(drop=True)
    )

    saved_reference = (
        previous_reference[reference_columns]
        .reset_index(drop=True)
    )

    if not current_reference.equals(
        saved_reference
    ):

        raise ValueError(
            "Reference gallery differs from "
            "the CNN experiment."
        )

    if previous_development[
        "image_path"
    ].duplicated().any():

        raise ValueError(
            "Duplicate saved development paths."
        )

    current_development = development.set_index(
        "image_path"
    )

    saved_paths = previous_development[
        "image_path"
    ].tolist()

    development = (
        current_development
        .loc[saved_paths]
        .reset_index()
    )

    current_alignment = normalize_alignment(
        development
    )

    previous_alignment = normalize_alignment(
        previous_development
    )

    if not current_alignment.equals(
        previous_alignment
    ):

        print(
            current_alignment.compare(
                previous_alignment
            )
        )

        raise ValueError(
            "Development labels differ from "
            "the CNN experiment."
        )

    current_hashes = (
        development[
            ["image_path", "sha256"]
        ]
        .sort_values("image_path")
        .reset_index(drop=True)
    )

    previous_hashes = (
        previous_development[
            ["image_path", "sha256"]
        ]
        .sort_values("image_path")
        .reset_index(drop=True)
    )

    if not current_hashes.equals(
        previous_hashes
    ):

        raise ValueError(
            "Development image hashes differ."
        )

    expected_counts = (
        {
            "known_medicines": 10,
            "unknown_medicines": 3,
            "non_medicines": 3
        }
        if mode == "pilot"
        else {
            "known_medicines": 70,
            "unknown_medicines": 10,
            "non_medicines": 10
        }
    )

    if (
        development["category"]
        .value_counts()
        .to_dict()
        != expected_counts
    ):

        raise ValueError(
            "Unexpected development distribution."
        )

    print("\nDATASET ALIGNMENT VERIFIED")

    print(
        f"Reference images: {len(reference)}"
    )

    print(
        f"Development images: {len(development)}"
    )

    print(
        "Reference IDs, image paths, labels "
        "and file hashes match the CNN experiment."
    )

    return (
        reference.reset_index(drop=True),
        development.reset_index(drop=True)
    )


# ==================================================
# 5. IMAGE PREPROCESSING
# ==================================================

def preprocess_image(path, processor):

    with Image.open(path) as image:

        image = ImageOps.exif_transpose(
            image
        )

        image = image.convert("RGBA")

        background = Image.new(
            "RGBA",
            image.size,
            (255, 255, 255, 255)
        )

        background.alpha_composite(image)

        image = background.convert("RGB")

        image = ImageOps.pad(
            image,
            (IMAGE_SIZE, IMAGE_SIZE),
            method=Image.Resampling.BICUBIC,
            color=(255, 255, 255)
        )

        inputs = processor(
            images=image,
            do_resize=False,
            do_center_crop=False,
            return_tensors="pt"
        )

    return {
        key: value.to(DEVICE)
        for key, value in inputs.items()
    }


# ==================================================
# 6. EXTRACT DINOV2 CLS EMBEDDING
# ==================================================

def extract_feature(path, processor, model):

    start = time.perf_counter()

    inputs = preprocess_image(
        path,
        processor
    )

    with torch.inference_mode():

        outputs = model(**inputs)

        features = outputs.last_hidden_state[
            :, 0, :
        ]

        if not torch.isfinite(features).all():

            raise ValueError(
                "Non-finite feature values."
            )

        if torch.linalg.vector_norm(
            features
        ).item() <= 1e-12:

            raise ValueError(
                "Zero feature vector."
            )

        features = F.normalize(
            features,
            p=2,
            dim=1
        )

    vector = (
        features.squeeze(0)
        .cpu()
        .numpy()
        .astype(np.float32)
    )

    if vector.shape != (FEATURE_DIMENSION,):

        raise ValueError(
            f"Invalid feature shape: {vector.shape}"
        )

    elapsed = time.perf_counter() - start

    return vector, elapsed


# ==================================================
# 7. EXPERIMENT FINGERPRINT
# ==================================================

def validate_configuration(
    reference,
    development,
    processor,
    model,
    folder,
    mode
):

    import transformers

    digest = hashlib.sha256()

    for path in [
        Path(__file__),
        Path(cnn.__file__),
        cnn.DATASET_PATH,
        cnn.MANIFEST_PATH
    ]:

        digest.update(
            cnn.sha256_file(path).encode()
        )

    for data in [reference, development]:

        for _, row in data.iterrows():

            digest.update(
                str(row["image_path"]).encode()
            )

            digest.update(
                str(row["sha256"]).encode()
            )

    configuration = {
        "stage": "09C-2",
        "model": MODEL_NAME,
        "model_revision": getattr(
            model.config,
            "_commit_hash",
            None
        ),
        "mode": mode,
        "device": str(DEVICE),
        "torch_version": str(torch.__version__),
        "transformers_version": (
            transformers.__version__
        ),
        "feature_dimension": FEATURE_DIMENSION,
        "image_size": IMAGE_SIZE,
        "embedding": "CLS token",
        "reference_count": len(reference),
        "development_count": len(development),
        "processor_mean": processor.image_mean,
        "processor_std": processor.image_std,
        "preprocessing": (
            "EXIF correction, RGB conversion, "
            "aspect-preserving white padding, "
            "DINOv2 normalization"
        ),
        "fingerprint": digest.hexdigest(),
        "dataset_role": "Development",
        "custom_training": False
    }

    path = folder / "run_manifest.json"

    if path.exists():

        with open(
            path,
            encoding="utf-8"
        ) as file:

            previous = json.load(file)

        if previous != configuration:

            raise RuntimeError(
                "Experiment configuration changed. "
                "Preserve previous results before "
                "starting a new experiment."
            )

    else:

        # Do not silently adopt old checkpoints.

        checkpoint_exists = any(
            any(
                (folder / name).glob("*.npy")
            )
            for name in [
                "reference_checkpoint",
                "development_checkpoint"
            ]
        )

        if checkpoint_exists:

            raise RuntimeError(
                "Existing checkpoints have no active "
                "matching run manifest. Use "
                "--reports-only for the completed "
                "pilot comparison."
            )

        cnn.save_json(
            configuration,
            path
        )


# ==================================================
# 8. CHECKPOINTED FEATURE EXTRACTION
# ==================================================

def extract_feature_matrix(
    data,
    processor,
    model,
    folder,
    prefix
):

    checkpoint_folder = (
        folder / f"{prefix}_checkpoint"
    )

    checkpoint_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    vectors = []
    metadata = []

    for index, row in data.iterrows():

        identifier = hashlib.sha256(
            str(row["image_path"]).encode()
        ).hexdigest()[:24]

        vector_path = (
            checkpoint_folder
            / f"{identifier}.npy"
        )

        info_path = (
            checkpoint_folder
            / f"{identifier}.json"
        )

        if (
            vector_path.exists()
            and info_path.exists()
        ):

            vector = np.load(
                vector_path,
                allow_pickle=False
            )

            with open(
                info_path,
                encoding="utf-8"
            ) as file:

                info = json.load(file)

            if (
                info["image_sha256"]
                != row["sha256"]
            ):

                raise ValueError(
                    "Checkpoint image mismatch."
                )

            if (
                info["feature_sha256"]
                != cnn.sha256_file(vector_path)
            ):

                raise ValueError(
                    "Checkpoint feature mismatch."
                )

            elapsed = info[
                "execution_time_seconds"
            ]

            status = "RESUMED"

        else:

            vector, elapsed = extract_feature(
                ROOT / row["image_path"],
                processor,
                model
            )

            cnn.save_array(
                vector,
                vector_path
            )

            cnn.save_json({
                "image_sha256": row["sha256"],
                "feature_sha256": cnn.sha256_file(
                    vector_path
                ),
                "execution_time_seconds": elapsed
            }, info_path)

            status = "EXTRACTED"

        if (
            vector.shape != (FEATURE_DIMENSION,)
            or not np.isfinite(vector).all()
            or not np.isclose(
                np.linalg.norm(vector),
                1.0,
                atol=1e-4
            )
        ):

            raise ValueError(
                "Invalid saved feature vector."
            )

        vectors.append(vector)

        record = row.to_dict()

        record["feature_index"] = index

        record["execution_time_seconds"] = (
            elapsed
        )

        metadata.append(record)

        print(
            f"DINOv2 | {prefix} | "
            f"{index + 1}/{len(data)} | "
            f"{Path(row['image_path']).name} | "
            f"{status}",
            flush=True
        )

    matrix = np.stack(vectors)

    metadata = pd.DataFrame(metadata)

    cnn.save_array(
        matrix,
        folder / f"{prefix}_features.npy"
    )

    cnn.save_csv(
        metadata,
        folder / f"{prefix}_metadata.csv"
    )

    print(
        f"{prefix} feature matrix: {matrix.shape}"
    )

    return matrix, metadata


# ==================================================
# 9. REFERENCE FEATURE AUDIT
# ==================================================

def audit_reference_features(
    reference_matrix,
    reference_metadata,
    reference,
    folder
):

    if reference_matrix.shape != (
        168,
        FEATURE_DIMENSION
    ):

        raise ValueError(
            "Unexpected reference matrix shape."
        )

    for column in [
        "drug_id",
        "image_path",
        "sha256"
    ]:

        actual = (
            reference_metadata[column]
            .astype(str)
            .reset_index(drop=True)
        )

        expected = (
            reference[column]
            .astype(str)
            .reset_index(drop=True)
        )

        if not actual.equals(expected):

            raise ValueError(
                f"Reference alignment failed: {column}"
            )

    if not np.array_equal(
        reference_metadata[
            "feature_index"
        ].to_numpy(),
        np.arange(len(reference))
    ):

        raise ValueError(
            "Feature index alignment failed."
        )

    if not np.isfinite(
        reference_matrix
    ).all():

        raise ValueError(
            "Invalid reference feature values."
        )

    similarity = np.clip(
        reference_matrix @ reference_matrix.T,
        -1.0,
        1.0
    )

    predictions = np.argmax(
        similarity,
        axis=1
    )

    diagonal = np.diag(similarity)

    if not np.allclose(
        diagonal,
        1.0,
        atol=1e-4
    ):

        raise ValueError(
            "Reference normalization audit failed."
        )

    correct = int(
        (
            predictions
            == np.arange(len(reference))
        ).sum()
    )

    audit = {
        "reference_count": len(reference),
        "feature_dimension": FEATURE_DIMENSION,
        "medicine_id_alignment_passed": True,
        "image_path_alignment_passed": True,
        "image_hash_alignment_passed": True,
        "feature_index_alignment_passed": True,
        "normalization_passed": True,
        "self_retrieval_correct": correct,
        "self_retrieval_accuracy_percent": (
            correct / len(reference) * 100
        ),
        "minimum_self_similarity": float(
            diagonal.min()
        ),
        "maximum_self_similarity": float(
            diagonal.max()
        ),
        "independent_accuracy_measurement": False
    }

    cnn.save_json(
        audit,
        folder / "reference_feature_audit.json"
    )

    print("\nREFERENCE FEATURE AUDIT")

    for key, value in audit.items():
        print(f"{key}: {value}")

    return audit


# ==================================================
# 10. VALIDATE SAVED EVALUATION RESULTS
# ==================================================

def validate_saved_results(
    results,
    development,
    reference,
    model_name
):

    if len(results) != len(development):

        raise ValueError(
            f"Unexpected evaluation count: {model_name}"
        )

    if results["image_path"].duplicated().any():

        raise ValueError(
            f"Duplicate evaluation paths: {model_name}"
        )

    if not normalize_alignment(results).equals(
        normalize_alignment(development)
    ):

        raise ValueError(
            f"Evaluation label mismatch: {model_name}"
        )

    if not (
        results["model"] == model_name
    ).all():

        raise ValueError(
            f"Incorrect model identifier: {model_name}"
        )

    if not (
        results["status"] == "SUCCESS"
    ).all():

        raise ValueError(
            f"Unsuccessful evaluation rows: {model_name}"
        )

    valid_ids = set(
        reference["drug_id"].astype(str)
    )

    if not results["predicted_id"].astype(str).isin(
        valid_ids
    ).all():

        raise ValueError(
            f"Invalid predicted medicine ID: {model_name}"
        )

    known = results[
        results["category"] == "known_medicines"
    ].copy()

    actual_correct = (
        known["predicted_id"].astype(str)
        == known["expected_id"].astype(str)
    )

    saved_correct = (
        known["top1_correct"]
        .map(safe_bool)
    )

    if not np.array_equal(
        actual_correct.to_numpy(),
        saved_correct.to_numpy()
    ):

        raise ValueError(
            f"Incorrect saved Top-1 flags: {model_name}"
        )

    print(
        f"Saved results validated: {model_name}"
    )


# ==================================================
# 11. COMPARE DINOV2 WITH CNN MODELS
# ==================================================

def compare_with_cnn(
    dinov2_summary,
    dinov2_results,
    folder,
    mode,
    reference,
    development
):

    cnn_folder = CNN_OUTPUT_ROOT / mode

    summaries = []
    evaluations = []

    cnn_models = [
        "resnet50",
        "efficientnet_b0",
        "efficientnet_b3"
    ]

    expected_alignment = normalize_alignment(
        dinov2_results
    )

    validate_saved_results(
        dinov2_results,
        development,
        reference,
        MODEL_KEY
    )

    for model_name in cnn_models:

        model_folder = (
            cnn_folder / model_name
        )

        with open(
            model_folder / "model_summary.json",
            encoding="utf-8"
        ) as file:

            model_summary = json.load(file)

        # FIX:
        # Preserve literal strings such as "nan".

        results = pd.read_csv(
            model_folder / "evaluation_results.csv",
            keep_default_na=False
        )

        validate_saved_results(
            results,
            development,
            reference,
            model_name
        )

        actual_alignment = normalize_alignment(
            results
        )

        if not actual_alignment.equals(
            expected_alignment
        ):

            print(
                actual_alignment.compare(
                    expected_alignment
                )
            )

            raise ValueError(
                f"Label mismatch: {model_name}"
            )

        known = results[
            results["category"]
            == "known_medicines"
        ]

        correct_count = int(
            known["top1_correct"]
            .map(safe_bool)
            .sum()
        )

        top5_count = int(
            known["top5_correct"]
            .map(safe_bool)
            .sum()
        )

        if correct_count != int(
            model_summary["top1_correct"]
        ):

            raise ValueError(
                f"Summary count mismatch: {model_name}"
            )

        if not np.isclose(
            correct_count / len(known) * 100,
            model_summary["top1_accuracy_percent"]
        ):

            raise ValueError(
                f"Summary Top-1 mismatch: {model_name}"
            )

        if not np.isclose(
            top5_count / len(known) * 100,
            model_summary["top5_accuracy_percent"]
        ):

            raise ValueError(
                f"Summary Top-5 mismatch: {model_name}"
            )

        summaries.append(model_summary)

        evaluations.append(results)

        print(
            f"Label comparison passed: {model_name}"
        )

    summaries.append(dinov2_summary)

    evaluations.append(dinov2_results)

    comparison = pd.DataFrame(summaries)

    combined = pd.concat(
        evaluations,
        ignore_index=True
    )

    numeric_columns = [
        "top1_similarity",
        "top2_similarity",
        "similarity_margin",
        "true_medicine_similarity",
        "true_medicine_rank",
        "feature_extraction_seconds",
        "ranking_seconds"
    ]

    for column in numeric_columns:

        if column in combined.columns:

            combined[column] = pd.to_numeric(
                combined[column],
                errors="coerce"
            )

    baseline_accuracy = float(
        comparison.loc[
            comparison["model"] == "resnet50",
            "top1_accuracy_percent"
        ].iloc[0]
    )

    comparison["accuracy_change_pp"] = (
        comparison["top1_accuracy_percent"]
        - baseline_accuracy
    )

    cnn.save_csv(
        comparison,
        folder / "four_model_comparison.csv"
    )

    cnn.save_csv(
        combined,
        folder / "combined_evaluation.csv"
    )

    baseline = combined[
        (combined["model"] == "resnet50")
        &
        (
            combined["category"]
            == "known_medicines"
        )
    ][
        [
            "image_path",
            "predicted_id",
            "top1_correct"
        ]
    ].rename(columns={
        "predicted_id": "baseline_prediction",
        "top1_correct": "baseline_correct"
    })

    baseline["baseline_correct"] = (
        baseline["baseline_correct"]
        .map(safe_bool)
    )

    transitions = []

    for model_name in [
        "efficientnet_b0",
        "efficientnet_b3",
        MODEL_KEY
    ]:

        current = combined[
            (combined["model"] == model_name)
            &
            (
                combined["category"]
                == "known_medicines"
            )
        ].copy()

        current["top1_correct"] = (
            current["top1_correct"]
            .map(safe_bool)
        )

        current = current.merge(
            baseline,
            on="image_path",
            validate="one_to_one"
        )

        current["transition"] = np.select(
            [
                current["baseline_correct"]
                & current["top1_correct"],

                ~current["baseline_correct"]
                & current["top1_correct"],

                current["baseline_correct"]
                & ~current["top1_correct"]
            ],
            [
                "Both correct",
                "Recovered",
                "Regressed"
            ],
            default="Both incorrect"
        )

        transitions.append(current)

    transitions = pd.concat(
        transitions,
        ignore_index=True
    )

    cnn.save_csv(
        transitions,
        folder / "prediction_transitions.csv"
    )

    transition_summary = pd.crosstab(
        transitions["model"],
        transitions["transition"]
    ).reindex(
        columns=[
            "Both correct",
            "Recovered",
            "Regressed",
            "Both incorrect"
        ],
        fill_value=0
    )

    transition_summary["net_improvement"] = (
        transition_summary["Recovered"]
        - transition_summary["Regressed"]
    )

    transition_summary.to_csv(
        folder / "transition_summary.csv"
    )

    dinov2_transitions = transitions[
        transitions["model"] == MODEL_KEY
    ]

    cnn.save_csv(
        dinov2_transitions[
            dinov2_transitions["transition"]
            == "Recovered"
        ],
        folder / "dinov2_recovered_predictions.csv"
    )

    cnn.save_csv(
        dinov2_transitions[
            dinov2_transitions["transition"]
            == "Regressed"
        ],
        folder / "dinov2_regressed_predictions.csv"
    )

    generate_graphs(
        comparison,
        combined,
        transition_summary,
        folder
    )

    best = comparison.sort_values(
        [
            "top1_accuracy_percent",
            "top5_accuracy_percent",
            "mean_query_extraction_seconds"
        ],
        ascending=[False, False, True]
    ).iloc[0]

    final_summary = {
        "stage": "09C-2",
        "mode": mode,
        "models_compared": len(comparison),
        "reference_images_per_model": 168,
        "development_images_per_model": len(
            dinov2_results
        ),
        "total_evaluation_records": len(combined),
        "resnet50_top1_accuracy_percent": (
            baseline_accuracy
        ),
        "dinov2_top1_accuracy_percent": (
            dinov2_summary[
                "top1_accuracy_percent"
            ]
        ),
        "dinov2_top5_accuracy_percent": (
            dinov2_summary[
                "top5_accuracy_percent"
            ]
        ),
        "dinov2_accuracy_change_pp": float(
            dinov2_summary[
                "top1_accuracy_percent"
            ] - baseline_accuracy
        ),
        "dinov2_recovered_predictions": int(
            transition_summary.loc[
                MODEL_KEY,
                "Recovered"
            ]
        ),
        "dinov2_regressed_predictions": int(
            transition_summary.loc[
                MODEL_KEY,
                "Regressed"
            ]
        ),
        "highest_accuracy_model": str(
            best["model"]
        ),
        "highest_accuracy_percent": float(
            best["top1_accuracy_percent"]
        ),
        "label_alignment_verified": True,
        "comparison_error_fixed": True,
        "execution_errors": 0,
        "custom_training_performed": False,
        "ocr_used": False,
        "original_pipeline_modified": False,
        "dataset_role": "Development",
        "independent_test_set": False,
        "model_approved_for_deployment": False
    }

    cnn.save_json(
        final_summary,
        folder / "final_summary.json"
    )

    print("\n" + "=" * 70)

    print("FINAL FOUR-MODEL COMPARISON")

    print("=" * 70)

    columns = [
        "model",
        "top1_correct",
        "top1_accuracy_percent",
        "top5_accuracy_percent",
        "accuracy_change_pp",
        "mean_query_extraction_seconds"
    ]

    print(
        comparison[columns]
        .round(4)
        .to_string(index=False)
    )

    print("\nPREDICTION TRANSITIONS")

    print(
        transition_summary.to_string()
    )

    print("\nFINAL SUMMARY")

    for key, value in final_summary.items():
        print(f"{key}: {value}")


# ==================================================
# 12. COMPARISON GRAPHS
# ==================================================

def generate_graphs(
    comparison,
    combined,
    transitions,
    folder
):

    graph_root = folder / "graphs"

    graph_root.mkdir(
        parents=True,
        exist_ok=True
    )

    # Graph 1: Recognition accuracy

    fig, ax = plt.subplots(
        figsize=(11, 6)
    )

    x = np.arange(len(comparison))

    ax.bar(
        x - 0.18,
        comparison["top1_accuracy_percent"],
        width=0.36,
        label="Top-1"
    )

    ax.bar(
        x + 0.18,
        comparison["top5_accuracy_percent"],
        width=0.36,
        label="Top-5"
    )

    ax.set_xticks(
        x,
        comparison["model"]
    )

    ax.set_ylim(0, 105)

    ax.set_ylabel("Accuracy (%)")

    ax.set_title(
        "CNN vs DINOv2 Visual Recognition"
    )

    ax.legend()

    cnn.save_graph(
        fig,
        graph_root / "01_accuracy_comparison.png"
    )

    # Graph 2: Extraction speed

    fig, ax = plt.subplots(
        figsize=(11, 6)
    )

    ax.bar(
        comparison["model"],
        comparison[
            "mean_query_extraction_seconds"
        ]
    )

    ax.set_ylabel("Seconds per photograph")

    ax.set_title(
        "Feature Extraction Speed"
    )

    cnn.save_graph(
        fig,
        graph_root / "02_extraction_speed.png"
    )

    # Graph 3: Feature dimensions

    fig, ax = plt.subplots(
        figsize=(11, 6)
    )

    ax.bar(
        comparison["model"],
        comparison["feature_dimension"]
    )

    ax.set_ylabel("Feature dimensions")

    ax.set_title(
        "Feature Vector Dimensions"
    )

    cnn.save_graph(
        fig,
        graph_root / "03_feature_dimensions.png"
    )

    # Graph 4: Prediction transitions

    fig, ax = plt.subplots(
        figsize=(11, 6)
    )

    transitions[
        ["Recovered", "Regressed"]
    ].plot(
        kind="bar",
        ax=ax
    )

    ax.set_ylabel("Photographs")

    ax.set_title(
        "Prediction Changes Relative to ResNet50"
    )

    cnn.save_graph(
        fig,
        graph_root / "04_prediction_transitions.png"
    )

    # Graph 5: Mean reciprocal rank

    fig, ax = plt.subplots(
        figsize=(11, 6)
    )

    ax.bar(
        comparison["model"],
        comparison["mean_reciprocal_rank"]
    )

    ax.set_ylabel("Mean reciprocal rank")

    ax.set_ylim(0, 1.05)

    ax.set_title(
        "Medicine Retrieval Ranking Performance"
    )

    cnn.save_graph(
        fig,
        graph_root / "05_mean_reciprocal_rank.png"
    )

    # Graph 6 and 7:
    # DINOv2 similarity and margin distributions

    subset = combined[
        combined["model"] == MODEL_KEY
    ].copy()

    known = (
        subset["category"] == "known_medicines"
    )

    correct = (
        subset["top1_correct"].map(safe_bool)
    )

    subset["analysis_group"] = (
        subset["category"]
    )

    subset.loc[
        known & correct,
        "analysis_group"
    ] = "Known correct"

    subset.loc[
        known & ~correct,
        "analysis_group"
    ] = "Known incorrect"

    subset["analysis_group"] = (
        subset["analysis_group"].replace({
            "unknown_medicines": "Unknown medicine",
            "non_medicines": "Non-medicine"
        })
    )

    groups = [
        "Known correct",
        "Known incorrect",
        "Unknown medicine",
        "Non-medicine"
    ]

    for metric in [
        "top1_similarity",
        "similarity_margin"
    ]:

        fig, ax = plt.subplots(
            figsize=(11, 6)
        )

        values = []
        labels = []

        for group in groups:

            scores = pd.to_numeric(
                subset.loc[
                    subset["analysis_group"] == group,
                    metric
                ],
                errors="coerce"
            ).dropna()

            if len(scores):

                values.append(
                    scores.to_numpy()
                )

                labels.append(group)

        if values:

            ax.boxplot(
                values,
                tick_labels=labels
            )

        ax.set_ylabel(
            metric.replace("_", " ")
        )

        ax.set_title(
            f"DINOv2: {metric}"
        )

        ax.tick_params(
            axis="x",
            rotation=15
        )

        cnn.save_graph(
            fig,
            graph_root / f"dinov2_{metric}.png"
        )


# ==================================================
# 13. RECOVER EXISTING COMPLETED EVALUATION
# ==================================================

def recover_existing_evaluation(
    reference,
    development,
    folder,
    mode
):

    print("\nREPORTS-ONLY RECOVERY MODE")

    print(
        "Existing features and evaluation results "
        "will be reused."
    )

    required_files = [
        "reference_features.npy",
        "development_features.npy",
        "reference_metadata.csv",
        "development_metadata.csv",
        "evaluation_results.csv",
        "model_summary.json",
        "run_manifest.json"
    ]

    for filename in required_files:

        path = folder / filename

        if not path.exists():
            raise FileNotFoundError(path)

    with open(
        folder / "run_manifest.json",
        encoding="utf-8"
    ) as file:

        previous_manifest = json.load(file)

    required_configuration = {
        "model": MODEL_NAME,
        "mode": mode,
        "feature_dimension": FEATURE_DIMENSION,
        "image_size": IMAGE_SIZE,
        "reference_count": len(reference),
        "development_count": len(development),
        "embedding": "CLS token"
    }

    for key, value in required_configuration.items():

        if previous_manifest.get(key) != value:

            raise ValueError(
                f"Saved configuration mismatch: {key}"
            )

    reference_matrix = np.load(
        folder / "reference_features.npy",
        allow_pickle=False
    )

    development_matrix = np.load(
        folder / "development_features.npy",
        allow_pickle=False
    )

    reference_metadata = pd.read_csv(
        folder / "reference_metadata.csv",
        keep_default_na=False
    )

    development_metadata = pd.read_csv(
        folder / "development_metadata.csv",
        keep_default_na=False
    )

    audit_reference_features(
        reference_matrix,
        reference_metadata,
        reference,
        folder
    )

    if development_matrix.shape != (
        len(development),
        FEATURE_DIMENSION
    ):

        raise ValueError(
            "Invalid development matrix shape."
        )

    if not np.isfinite(
        development_matrix
    ).all():

        raise ValueError(
            "Invalid development feature values."
        )

    if not np.allclose(
        np.linalg.norm(
            development_matrix,
            axis=1
        ),
        1.0,
        atol=1e-4
    ):

        raise ValueError(
            "Development normalization failed."
        )

    if not normalize_alignment(
        development_metadata
    ).equals(
        normalize_alignment(development)
    ):

        raise ValueError(
            "Development metadata mismatch."
        )

    for prefix, matrix, metadata, source in [
        (
            "reference",
            reference_matrix,
            reference_metadata,
            reference
        ),
        (
            "development",
            development_matrix,
            development_metadata,
            development
        )
    ]:

        for column in [
            "image_path",
            "sha256"
        ]:

            if not (
                metadata[column]
                .astype(str)
                .reset_index(drop=True)
                .equals(
                    source[column]
                    .astype(str)
                    .reset_index(drop=True)
                )
            ):

                raise ValueError(
                    f"{prefix} mismatch: {column}"
                )

        if not np.array_equal(
            metadata["feature_index"].to_numpy(),
            np.arange(len(source))
        ):

            raise ValueError(
                f"{prefix} feature index mismatch."
            )

        checkpoint_folder = (
            folder / f"{prefix}_checkpoint"
        )

        for index, row in source.iterrows():

            identifier = hashlib.sha256(
                str(row["image_path"]).encode()
            ).hexdigest()[:24]

            vector_path = (
                checkpoint_folder
                / f"{identifier}.npy"
            )

            info_path = (
                checkpoint_folder
                / f"{identifier}.json"
            )

            with open(
                info_path,
                encoding="utf-8"
            ) as file:

                info = json.load(file)

            if (
                info["image_sha256"]
                != row["sha256"]
            ):

                raise ValueError(
                    "Recovery image hash mismatch."
                )

            if (
                info["feature_sha256"]
                != cnn.sha256_file(vector_path)
            ):

                raise ValueError(
                    "Recovery feature hash mismatch."
                )

            vector = np.load(
                vector_path,
                allow_pickle=False
            )

            if not np.array_equal(
                vector,
                matrix[index]
            ):

                raise ValueError(
                    "Checkpoint and matrix mismatch."
                )

        print(
            f"{prefix} checkpoint integrity verified."
        )

    # Recalculate rankings from saved feature vectors.
    # No neural network inference is performed.

    results = cnn.evaluate_visual_recognition(
        reference_matrix,
        reference_metadata,
        development_matrix,
        development_metadata,
        MODEL_KEY,
        folder
    )

    summary = cnn.summarize_model(
        results,
        reference_metadata,
        MODEL_KEY,
        folder
    )

    compare_with_cnn(
        summary,
        results,
        folder,
        mode,
        reference,
        development
    )

    recovery_report = {
        "stage": "09C-2",
        "mode": mode,
        "recovery_type": "Reports-only",
        "previous_manifest_preserved": True,
        "previous_manifest_sha256": cnn.sha256_file(
            folder / "run_manifest.json"
        ),
        "updated_script_sha256": cnn.sha256_file(
            Path(__file__)
        ),
        "reference_matrix_sha256": cnn.sha256_file(
            folder / "reference_features.npy"
        ),
        "development_matrix_sha256": cnn.sha256_file(
            folder / "development_features.npy"
        ),
        "reference_checkpoint_integrity_verified": True,
        "development_checkpoint_integrity_verified": True,
        "label_normalization_applied": True,
        "model_reloaded": False,
        "features_reextracted": False,
        "rankings_recalculated": True,
        "comparison_reports_generated": True,
        "original_pipeline_modified": False
    }

    cnn.save_json(
        recovery_report,
        folder / "comparison_recovery_report.json"
    )

    print("\nREPORT RECOVERY COMPLETED")

    print(
        "No model download or feature "
        "extraction was required."
    )


# ==================================================
# 14. MAIN EXECUTION
# ==================================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=["pilot", "full"],
        default="pilot"
    )

    parser.add_argument(
        "--reports-only",
        action="store_true",
        help=(
            "Regenerate reports from completed "
            "feature matrices without model inference."
        )
    )

    args = parser.parse_args()

    folder = OUTPUT_ROOT / args.mode

    folder.mkdir(
        parents=True,
        exist_ok=True
    )

    print("=" * 70)

    print("MEDIGUARD AI")

    print(
        "STAGE 09C-2 - DINOV2 EVALUATION"
    )

    print("=" * 70)

    print(f"Device: {DEVICE}")

    print(f"Mode: {args.mode}")

    print(
        f"Reports only: {args.reports_only}"
    )

    reference, development = (
        load_experiment_data(args.mode)
    )

    if args.reports_only:

        recover_existing_evaluation(
            reference,
            development,
            folder,
            args.mode
        )

        print(
            f"\nResults saved to:\n{folder}"
        )

        print("\nSTAGE 09C-2 COMPLETE")

        return

    processor, model = load_dinov2()

    validate_configuration(
        reference,
        development,
        processor,
        model,
        folder,
        args.mode
    )

    cnn.save_csv(
        reference,
        folder / "reference_manifest.csv"
    )

    cnn.save_csv(
        development,
        folder / "development_manifest.csv"
    )

    reference_matrix, reference_metadata = (
        extract_feature_matrix(
            reference,
            processor,
            model,
            folder,
            "reference"
        )
    )

    audit_reference_features(
        reference_matrix,
        reference_metadata,
        reference,
        folder
    )

    development_matrix, development_metadata = (
        extract_feature_matrix(
            development,
            processor,
            model,
            folder,
            "development"
        )
    )

    results = cnn.evaluate_visual_recognition(
        reference_matrix,
        reference_metadata,
        development_matrix,
        development_metadata,
        MODEL_KEY,
        folder
    )

    summary = cnn.summarize_model(
        results,
        reference_metadata,
        MODEL_KEY,
        folder
    )

    compare_with_cnn(
        summary,
        results,
        folder,
        args.mode,
        reference,
        development
    )

    del model
    del processor

    gc.collect()

    print(
        f"\nResults saved to:\n{folder}"
    )

    print("\nSTAGE 09C-2 COMPLETE")


if __name__ == "__main__":

    main()
