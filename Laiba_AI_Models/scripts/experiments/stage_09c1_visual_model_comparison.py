
import argparse
import gc
import hashlib
import json
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd

import torch
import torch.nn.functional as F

from PIL import Image, ImageOps

from torchvision import transforms

from torchvision.models import (
    resnet50,
    ResNet50_Weights,
    efficientnet_b0,
    EfficientNet_B0_Weights,
    efficientnet_b3,
    EfficientNet_B3_Weights
)

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


# ==================================================
# 1. CONFIGURATION
# ==================================================

ROOT = Path(__file__).resolve().parents[2]

REFERENCE_ROOT = (
    ROOT / "datasets" / "medicine_images"
)

MANIFEST_PATH = (
    ROOT
    / "results"
    / "experiments"
    / "stage_08a_dataset_validation"
    / "independent_dataset_manifest.csv"
)

DATASET_PATH = (
    ROOT.parent
    / "Hamza_Backend"
    / "datasets"
    / "MediGuard_AI_Dataset_V12.xlsx"
)

OUTPUT_ROOT = (
    ROOT
    / "results"
    / "experiments"
    / "stage_09c1_visual_model_comparison"
)

MODELS = {
    "resnet50": {
        "image_size": 224,
        "feature_dimension": 2048
    },
    "efficientnet_b0": {
        "image_size": 224,
        "feature_dimension": 1280
    },
    "efficientnet_b3": {
        "image_size": 300,
        "feature_dimension": 1536
    }
}

VALID_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".bmp",
    ".jfif",
    ".tif",
    ".tiff"
}

DEVICE = torch.device("cpu")

torch.set_num_threads(
    min(4, os.cpu_count() or 1)
)

torch.manual_seed(42)


# ==================================================
# 2. HELPER FUNCTIONS
# ==================================================

def sha256_file(path):

    digest = hashlib.sha256()

    with open(path, "rb") as file:

        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):

            digest.update(chunk)

    return digest.hexdigest()


def save_json(data, path):

    temporary = path.with_suffix(".tmp")

    with open(
        temporary,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=4,
            allow_nan=False
        )

    os.replace(temporary, path)


def save_csv(data, path):

    temporary = path.with_suffix(".tmp")

    data.to_csv(
        temporary,
        index=False
    )

    os.replace(temporary, path)


def save_array(array, path):

    temporary = path.with_suffix(".tmp")

    with open(temporary, "wb") as file:

        np.save(file, array)

    os.replace(temporary, path)


def as_bool(value):

    return str(value).strip().lower() in {
        "true",
        "1",
        "1.0"
    }


def percentage(numerator, denominator):

    if denominator == 0:

        return None

    return float(
        numerator / denominator * 100
    )


def save_graph(fig, path):

    fig.tight_layout()

    fig.savefig(
        path,
        dpi=180,
        bbox_inches="tight"
    )

    plt.close(fig)


# ==================================================
# 3. LOAD MEDICINE DATASET
# ==================================================

def load_medicine_dataset():

    dataset = pd.read_excel(
        DATASET_PATH,
        sheet_name="Medicines"
    ).fillna("")

    dataset.columns = (
        dataset.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    dataset["drug_id"] = (
        dataset["drug_id"]
        .astype(str)
        .str.strip()
    )

    if len(dataset) != 168:

        raise ValueError(
            "Expected 168 medicine records."
        )

    if dataset["drug_id"].duplicated().any():

        raise ValueError(
            "Duplicate medicine IDs."
        )

    return dataset


# ==================================================
# 4. LOAD REFERENCE IMAGES
# ==================================================

def load_reference_images(dataset):

    records = []

    for _, row in dataset.iterrows():

        drug_id = row["drug_id"]

        folder = (
            REFERENCE_ROOT
            / drug_id
            / "box"
        )

        if not folder.is_dir():

            raise FileNotFoundError(folder)

        images = sorted([
            path
            for path in folder.rglob("*")
            if path.is_file()
            and path.suffix.lower()
            in VALID_EXTENSIONS
        ])

        if len(images) != 1:

            raise ValueError(
                f"{drug_id}: expected exactly "
                f"one reference image, "
                f"found {len(images)}"
            )

        path = images[0]

        records.append({
            "drug_id": drug_id,
            "medicine_name": str(
                row.get("medicine_name", drug_id)
            ),
            "image_path": (
                path.relative_to(ROOT)
                .as_posix()
            ),
            "sha256": sha256_file(path)
        })

    reference = pd.DataFrame(records)

    reference = reference.sort_values(
        "drug_id"
    ).reset_index(drop=True)

    if len(reference) != 168:

        raise ValueError(
            "Invalid reference image count."
        )

    if reference["sha256"].duplicated().any():

        raise ValueError(
            "Duplicate reference images."
        )

    return reference


# ==================================================
# 5. LOAD DEVELOPMENT PHOTOGRAPHS
# ==================================================

def load_development_images(reference):

    data = pd.read_csv(MANIFEST_PATH)

    if len(data) != 90:

        raise ValueError(
            "Expected 90 development images."
        )

    if data["image_path"].duplicated().any():

        raise ValueError(
            "Duplicate development paths."
        )

    expected_counts = {
        "known_medicines": 70,
        "unknown_medicines": 10,
        "non_medicines": 10
    }

    if (
        data["category"].value_counts().to_dict()
        != expected_counts
    ):

        raise ValueError(
            "Unexpected category distribution."
        )

    reference_hashes = set(
        reference["sha256"]
    )

    reference_ids = set(
        reference["drug_id"]
    )

    for _, row in data.iterrows():

        path = ROOT / row["image_path"]

        if not path.is_file():

            raise FileNotFoundError(path)

        digest = sha256_file(path)

        if digest != row["sha256"]:

            raise ValueError(
                f"Image changed: {path}"
            )

        if digest in reference_hashes:

            raise ValueError(
                "Reference/development overlap."
            )

        if not as_bool(row["valid_image"]):

            raise ValueError(
                f"Invalid image: {path}"
            )

        if row["category"] == "known_medicines":

            if row["expected_id"] not in reference_ids:

                raise ValueError(
                    "Unknown expected medicine ID."
                )

    if data["sha256"].duplicated().any():

        raise ValueError(
            "Duplicate development images."
        )

    known = data[
        data["category"] == "known_medicines"
    ]

    if known["expected_id"].nunique() != 20:

        raise ValueError(
            "Expected 20 known medicine classes."
        )

    return data.sort_values(
        "image_path"
    ).reset_index(drop=True)


# ==================================================
# 6. MODEL LOADING
# ==================================================

def load_model(model_name):

    print(
        f"\nLoading model: {model_name}",
        flush=True
    )

    if model_name == "resnet50":

        weights = ResNet50_Weights.DEFAULT

        model = resnet50(weights=weights)

        model.fc = torch.nn.Identity()

    elif model_name == "efficientnet_b0":

        weights = EfficientNet_B0_Weights.DEFAULT

        model = efficientnet_b0(
            weights=weights
        )

        model.classifier = torch.nn.Identity()

    elif model_name == "efficientnet_b3":

        weights = EfficientNet_B3_Weights.DEFAULT

        model = efficientnet_b3(
            weights=weights
        )

        model.classifier = torch.nn.Identity()

    else:

        raise ValueError(
            f"Unsupported model: {model_name}"
        )

    model = model.to(DEVICE)

    model.eval()

    for parameter in model.parameters():

        parameter.requires_grad = False

    print(
        f"Model loaded: {model_name}",
        flush=True
    )

    return model, str(weights)


# ==================================================
# 7. IMAGE PREPROCESSING
# ==================================================

def build_transform(model_name):

    size = MODELS[model_name]["image_size"]

    return transforms.Compose([
        transforms.ToTensor(),

        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ]), size


def preprocess_image(path, transform, size):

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

        # Preserve aspect ratio and the complete
        # medicine packaging using white padding.

        image = ImageOps.pad(
            image,
            (size, size),
            method=Image.Resampling.BICUBIC,
            color=(255, 255, 255)
        )

        tensor = transform(image)

    return tensor.unsqueeze(0).to(DEVICE)


# ==================================================
# 8. FEATURE EXTRACTION
# ==================================================

def extract_feature(
    path,
    model,
    transform,
    size,
    expected_dimension
):

    start = time.perf_counter()

    tensor = preprocess_image(
        path,
        transform,
        size
    )

    with torch.inference_mode():

        features = model(tensor)

        features = features.flatten(
            start_dim=1
        )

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

    if vector.shape != (
        expected_dimension,
    ):

        raise ValueError(
            f"Unexpected feature shape: "
            f"{vector.shape}"
        )

    elapsed = (
        time.perf_counter() - start
    )

    return vector, elapsed


# ==================================================
# 9. EXPERIMENT FINGERPRINT
# ==================================================

def validate_configuration(
    reference,
    development,
    model_name,
    weights_name,
    folder,
    mode
):

    digest = hashlib.sha256()

    for path in [
        Path(__file__),
        DATASET_PATH,
        MANIFEST_PATH
    ]:

        digest.update(
            sha256_file(path).encode()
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
        "stage": "09C-1",
        "mode": mode,
        "model": model_name,
        "weights": weights_name,
        "device": str(DEVICE),
        "torch_version": str(torch.__version__),
        "reference_count": len(reference),
        "development_count": len(development),
        "image_size": MODELS[model_name][
            "image_size"
        ],
        "feature_dimension": MODELS[model_name][
            "feature_dimension"
        ],
        "preprocessing": (
            "EXIF correction, RGB conversion, "
            "aspect-ratio-preserving white padding, "
            "ImageNet normalization"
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
                "Preserve the existing results "
                "before starting a new run."
            )

    else:

        save_json(
            configuration,
            path
        )


# ==================================================
# 10. CHECKPOINTED FEATURE EXTRACTION
# ==================================================

def extract_feature_matrix(
    data,
    model,
    model_name,
    transform,
    size,
    folder,
    prefix
):

    dimension = MODELS[model_name][
        "feature_dimension"
    ]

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
                != sha256_file(vector_path)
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
                model,
                transform,
                size,
                dimension
            )

            save_array(
                vector,
                vector_path
            )

            save_json({
                "image_sha256": row["sha256"],
                "feature_sha256": sha256_file(
                    vector_path
                ),
                "execution_time_seconds": elapsed
            }, info_path)

            status = "EXTRACTED"

        if (
            vector.shape != (dimension,)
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
            f"{model_name} | {prefix} | "
            f"{index + 1}/{len(data)} | "
            f"{Path(row['image_path']).name} | "
            f"{status}",
            flush=True
        )

    matrix = np.stack(vectors)

    metadata = pd.DataFrame(metadata)

    save_array(
        matrix,
        folder / f"{prefix}_features.npy"
    )

    save_csv(
        metadata,
        folder / f"{prefix}_metadata.csv"
    )

    print(
        f"{prefix} feature matrix: "
        f"{matrix.shape}",
        flush=True
    )

    return matrix, metadata


# ==================================================
# 11. COSINE SIMILARITY AND RANKING
# ==================================================

def evaluate_visual_recognition(
    reference_matrix,
    reference_metadata,
    development_matrix,
    development_metadata,
    model_name,
    folder
):

    # Both feature matrices are L2 normalized.
    # Dot product therefore equals cosine similarity.

    similarity_matrix = np.clip(
        development_matrix
        @ reference_matrix.T,
        -1.0,
        1.0
    )

    save_array(
        similarity_matrix,
        folder / "similarity_matrix.npy"
    )

    reference_ids = (
        reference_metadata["drug_id"]
        .astype(str)
        .to_numpy()
    )

    reference_names = (
        reference_metadata["medicine_name"]
        .astype(str)
        .to_numpy()
    )

    results = []

    all_scores = []

    for index, row in development_metadata.iterrows():

        start = time.perf_counter()

        similarities = similarity_matrix[index]

        ranking = np.argsort(
            -similarities,
            kind="stable"
        )

        best_index = ranking[0]

        second_index = ranking[1]

        top5_indices = ranking[:5]

        predicted_id = reference_ids[
            best_index
        ]

        top5_ids = reference_ids[
            top5_indices
        ].tolist()

        known = (
            row["category"]
            == "known_medicines"
        )

        expected_id = str(
            row["expected_id"]
        )

        true_similarity = None

        true_rank = None

        if known:

            true_index = np.where(
                reference_ids == expected_id
            )[0][0]

            true_similarity = float(
                similarities[true_index]
            )

            true_rank = int(
                np.where(
                    ranking == true_index
                )[0][0] + 1
            )

        best_similarity = float(
            similarities[best_index]
        )

        second_similarity = float(
            similarities[second_index]
        )

        margin = (
            best_similarity
            - second_similarity
        )

        record = {
            "model": model_name,
            "image_path": row["image_path"],
            "category": row["category"],
            "expected_id": expected_id,
            "expected_medicine": row.get(
                "medicine_name",
                ""
            ),
            "predicted_id": predicted_id,
            "predicted_medicine": (
                reference_names[best_index]
            ),
            "top1_correct": (
                predicted_id == expected_id
                if known
                else None
            ),
            "top5_correct": (
                expected_id in top5_ids
                if known
                else None
            ),
            "top1_similarity": best_similarity,
            "top2_similarity": second_similarity,
            "similarity_margin": margin,
            "true_medicine_similarity": (
                true_similarity
            ),
            "true_medicine_rank": true_rank,
            "top5_ids": "|".join(top5_ids),
            "feature_extraction_seconds": (
                row["execution_time_seconds"]
            ),
            "ranking_seconds": (
                time.perf_counter() - start
            ),
            "status": "SUCCESS"
        }

        results.append(record)

        for rank, candidate_index in enumerate(
            ranking,
            start=1
        ):

            all_scores.append({
                "model": model_name,
                "image_path": row["image_path"],
                "category": row["category"],
                "expected_id": expected_id,
                "candidate_id": (
                    reference_ids[candidate_index]
                ),
                "rank": rank,
                "similarity": float(
                    similarities[candidate_index]
                )
            })

    results = pd.DataFrame(results)

    save_csv(
        results,
        folder / "evaluation_results.csv"
    )

    save_csv(
        pd.DataFrame(all_scores),
        folder / "all_candidate_scores.csv"
    )

    return results


# ==================================================
# 12. MODEL PERFORMANCE SUMMARY
# ==================================================

def summarize_model(
    results,
    reference_metadata,
    model_name,
    folder
):

    known = results[
        results["category"]
        == "known_medicines"
    ].copy()

    known["top1_correct"] = (
        known["top1_correct"].map(as_bool)
    )

    known["top5_correct"] = (
        known["top5_correct"].map(as_bool)
    )

    correct = known[
        known["top1_correct"]
    ]

    incorrect = known[
        ~known["top1_correct"]
    ]

    unknown = results[
        results["category"]
        == "unknown_medicines"
    ]

    non_medicine = results[
        results["category"]
        == "non_medicines"
    ]

    summary = {
        "model": model_name,
        "feature_dimension": MODELS[
            model_name
        ]["feature_dimension"],
        "image_size": MODELS[
            model_name
        ]["image_size"],
        "reference_images": len(
            reference_metadata
        ),
        "development_images": len(results),
        "known_images": len(known),
        "known_classes": int(
            known["expected_id"].nunique()
        ),
        "unknown_images": len(unknown),
        "non_medicine_images": len(non_medicine),
        "top1_correct": len(correct),
        "top1_incorrect": len(incorrect),
        "top1_accuracy_percent": percentage(
            len(correct),
            len(known)
        ),
        "top5_accuracy_percent": percentage(
            int(known["top5_correct"].sum()),
            len(known)
        ),
        "mean_reciprocal_rank": float(
            (
                1.0
                / known["true_medicine_rank"]
            ).mean()
        ),
        "mean_true_medicine_similarity": float(
            known[
                "true_medicine_similarity"
            ].mean()
        ),
        "mean_correct_top1_similarity": (
            float(
                correct["top1_similarity"].mean()
            )
            if len(correct)
            else None
        ),
        "mean_incorrect_top1_similarity": (
            float(
                incorrect["top1_similarity"].mean()
            )
            if len(incorrect)
            else None
        ),
        "mean_correct_margin": (
            float(
                correct["similarity_margin"].mean()
            )
            if len(correct)
            else None
        ),
        "mean_incorrect_margin": (
            float(
                incorrect["similarity_margin"].mean()
            )
            if len(incorrect)
            else None
        ),
        "mean_unknown_top1_similarity": float(
            unknown["top1_similarity"].mean()
        ),
        "mean_non_medicine_top1_similarity": float(
            non_medicine["top1_similarity"].mean()
        ),
        "mean_reference_extraction_seconds": float(
            reference_metadata[
                "execution_time_seconds"
            ].mean()
        ),
        "mean_query_extraction_seconds": float(
            results[
                "feature_extraction_seconds"
            ].mean()
        ),
        "execution_errors": 0,
        "custom_training": False,
        "ocr_used": False,
        "independent_test_set": False,
        "acceptance_threshold_applied": False
    }

    save_json(
        summary,
        folder / "model_summary.json"
    )

    save_csv(
        pd.DataFrame([summary]),
        folder / "model_summary.csv"
    )

    save_csv(
        incorrect,
        folder / "incorrect_predictions.csv"
    )

    confusion = (
        incorrect.groupby([
            "expected_id",
            "predicted_id"
        ])
        .size()
        .reset_index(name="count")
        .sort_values(
            "count",
            ascending=False
        )
    )

    save_csv(
        confusion,
        folder / "confusion_pairs.csv"
    )

    class_performance = (
        known.groupby("expected_id")
        .agg(
            images=("expected_id", "size"),
            correct=("top1_correct", "sum"),
            top5_correct=("top5_correct", "sum")
        )
        .reset_index()
    )

    class_performance["accuracy_percent"] = (
        class_performance["correct"]
        / class_performance["images"]
        * 100
    )

    save_csv(
        class_performance,
        folder / "class_performance.csv"
    )

    results = results.copy()

    results["analysis_group"] = (
        results["category"]
    )

    known_mask = (
        results["category"]
        == "known_medicines"
    )

    correct_mask = (
        results["top1_correct"].map(as_bool)
    )

    results.loc[
        known_mask & correct_mask,
        "analysis_group"
    ] = "Known correct"

    results.loc[
        known_mask & ~correct_mask,
        "analysis_group"
    ] = "Known incorrect"

    results["analysis_group"] = (
        results["analysis_group"].replace({
            "unknown_medicines": "Unknown medicine",
            "non_medicines": "Non-medicine"
        })
    )

    score_summary = (
        results.groupby("analysis_group")[
            [
                "top1_similarity",
                "similarity_margin"
            ]
        ]
        .agg([
            "count",
            "mean",
            "median",
            "min",
            "max",
            "std"
        ])
    )

    score_summary.to_csv(
        folder / "score_distribution.csv"
    )

    print("\nMODEL SUMMARY")

    for key, value in summary.items():

        print(f"{key}: {value}")

    return summary


# ==================================================
# 13. RUN ONE MODEL
# ==================================================

def run_model(
    model_name,
    reference,
    development,
    output_root,
    mode
):

    folder = output_root / model_name

    folder.mkdir(
        parents=True,
        exist_ok=True
    )

    model, weights_name = load_model(
        model_name
    )

    validate_configuration(
        reference,
        development,
        model_name,
        weights_name,
        folder,
        mode
    )

    transform, size = build_transform(
        model_name
    )

    reference_matrix, reference_metadata = (
        extract_feature_matrix(
            reference,
            model,
            model_name,
            transform,
            size,
            folder,
            "reference"
        )
    )

    development_matrix, development_metadata = (
        extract_feature_matrix(
            development,
            model,
            model_name,
            transform,
            size,
            folder,
            "development"
        )
    )

    results = evaluate_visual_recognition(
        reference_matrix,
        reference_metadata,
        development_matrix,
        development_metadata,
        model_name,
        folder
    )

    summary = summarize_model(
        results,
        reference_metadata,
        model_name,
        folder
    )

    del model

    del reference_matrix

    del development_matrix

    gc.collect()

    return summary


# ==================================================
# 14. COMPARE ALL MODELS
# ==================================================

def compare_models(output_root):

    summaries = []

    evaluations = []

    for model_name in MODELS:

        folder = output_root / model_name

        summary_path = (
            folder / "model_summary.json"
        )

        evaluation_path = (
            folder / "evaluation_results.csv"
        )

        if not (
            summary_path.exists()
            and evaluation_path.exists()
        ):

            print(
                f"Comparison pending: "
                f"{model_name}"
            )

            return

        with open(
            summary_path,
            encoding="utf-8"
        ) as file:

            summaries.append(
                json.load(file)
            )

        evaluations.append(
            pd.read_csv(evaluation_path)
        )

    summary = pd.DataFrame(summaries)

    combined = pd.concat(
        evaluations,
        ignore_index=True
    )

    expected_paths = set(
        evaluations[0]["image_path"]
    )

    for evaluation in evaluations:

        if (
            set(evaluation["image_path"])
            != expected_paths
            or evaluation["image_path"]
            .duplicated().any()
        ):

            raise ValueError(
                "Models evaluated different images."
            )

    baseline_accuracy = float(
        summary.loc[
            summary["model"] == "resnet50",
            "top1_accuracy_percent"
        ].iloc[0]
    )

    summary["accuracy_change_pp"] = (
        summary["top1_accuracy_percent"]
        - baseline_accuracy
    )

    save_csv(
        summary,
        output_root / "model_comparison.csv"
    )

    save_csv(
        combined,
        output_root / "combined_evaluation.csv"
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
        baseline["baseline_correct"].map(as_bool)
    )

    transitions = []

    for model_name in [
        "efficientnet_b0",
        "efficientnet_b3"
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
            current["top1_correct"].map(as_bool)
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

    save_csv(
        transitions,
        output_root / "prediction_transitions.csv"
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
        output_root / "transition_summary.csv"
    )

    generate_comparison_graphs(
        summary,
        combined,
        transition_summary,
        output_root
    )

    best = summary.sort_values(
        [
            "top1_accuracy_percent",
            "top5_accuracy_percent",
            "mean_query_extraction_seconds"
        ],
        ascending=[False, False, True]
    ).iloc[0]

    final_report = {
        "stage": "09C-1",
        "models_evaluated": len(summary),
        "reference_images_per_model": int(
            summary["reference_images"].iloc[0]
        ),
        "development_images_per_model": int(
            summary["development_images"].iloc[0]
        ),
        "total_evaluation_records": len(combined),
        "resnet50_visual_accuracy_percent": (
            baseline_accuracy
        ),
        "highest_accuracy_model": str(
            best["model"]
        ),
        "highest_visual_accuracy_percent": float(
            best["top1_accuracy_percent"]
        ),
        "accuracy_change_pp": float(
            best["accuracy_change_pp"]
        ),
        "execution_errors": 0,
        "custom_training_performed": False,
        "ocr_used": False,
        "original_pipeline_modified": False,
        "independent_test_set": False,
        "model_approved_for_deployment": False
    }

    save_json(
        final_report,
        output_root / "final_summary.json"
    )

    print("\n" + "=" * 70)

    print("FINAL MODEL COMPARISON")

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
        summary[columns]
        .round(4)
        .to_string(index=False)
    )

    print("\nPREDICTION TRANSITIONS")

    print(
        transition_summary.to_string()
    )

    print("\nFINAL SUMMARY")

    for key, value in final_report.items():

        print(f"{key}: {value}")

    print(
        f"\nResults saved to:\n{output_root}"
    )

    print("\nSTAGE 09C-1 COMPLETE")


# ==================================================
# 15. GENERATE COMPARISON GRAPHS
# ==================================================

def generate_comparison_graphs(
    summary,
    combined,
    transitions,
    output_root
):

    graph_root = output_root / "graphs"

    graph_root.mkdir(
        parents=True,
        exist_ok=True
    )

    # Graph 1: Top-1 and Top-5 accuracy

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    x = np.arange(len(summary))

    ax.bar(
        x - 0.18,
        summary["top1_accuracy_percent"],
        width=0.36,
        label="Top-1"
    )

    ax.bar(
        x + 0.18,
        summary["top5_accuracy_percent"],
        width=0.36,
        label="Top-5"
    )

    ax.set_xticks(
        x,
        summary["model"]
    )

    ax.set_ylim(0, 105)

    ax.set_ylabel("Accuracy (%)")

    ax.set_title(
        "Visual Recognition Accuracy"
    )

    ax.legend()

    save_graph(
        fig,
        graph_root / "01_accuracy_comparison.png"
    )

    # Graph 2: Feature extraction time

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    ax.bar(
        summary["model"],
        summary[
            "mean_query_extraction_seconds"
        ]
    )

    ax.set_ylabel("Seconds per photograph")

    ax.set_title(
        "Feature Extraction Time"
    )

    save_graph(
        fig,
        graph_root / "02_extraction_time.png"
    )

    # Graph 3: Similarity distributions

    groups = [
        "Known correct",
        "Known incorrect",
        "Unknown medicine",
        "Non-medicine"
    ]

    combined = combined.copy()

    combined["analysis_group"] = (
        combined["category"]
    )

    known = (
        combined["category"]
        == "known_medicines"
    )

    correct = (
        combined["top1_correct"].map(as_bool)
    )

    combined.loc[
        known & correct,
        "analysis_group"
    ] = "Known correct"

    combined.loc[
        known & ~correct,
        "analysis_group"
    ] = "Known incorrect"

    combined["analysis_group"] = (
        combined["analysis_group"].replace({
            "unknown_medicines": "Unknown medicine",
            "non_medicines": "Non-medicine"
        })
    )

    for model_name in MODELS:

        subset = combined[
            combined["model"] == model_name
        ]

        for metric in [
            "top1_similarity",
            "similarity_margin"
        ]:

            fig, ax = plt.subplots(
                figsize=(10, 6)
            )

            values = []

            labels = []

            for group in groups:

                scores = subset.loc[
                    subset["analysis_group"]
                    == group,
                    metric
                ].dropna()

                if len(scores):

                    values.append(
                        scores.to_numpy()
                    )

                    labels.append(group)

            ax.boxplot(
                values,
                tick_labels=labels
            )

            ax.set_ylabel(
                metric.replace("_", " ")
            )

            ax.set_title(
                f"{model_name}: {metric}"
            )

            ax.tick_params(
                axis="x",
                rotation=15
            )

            save_graph(
                fig,
                graph_root
                / f"{model_name}_{metric}.png"
            )

    # Graph 9: Prediction transitions

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    transitions[
        ["Recovered", "Regressed"]
    ].plot(
        kind="bar",
        ax=ax
    )

    ax.set_ylabel("Number of photographs")

    ax.set_title(
        "Recovered and Regressed Predictions"
    )

    save_graph(
        fig,
        graph_root / "09_prediction_transitions.png"
    )

    # Graph 10: Feature dimensions

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    ax.bar(
        summary["model"],
        summary["feature_dimension"]
    )

    ax.set_ylabel("Feature dimensions")

    ax.set_title(
        "Feature Vector Size Comparison"
    )

    save_graph(
        fig,
        graph_root / "10_feature_dimensions.png"
    )


# ==================================================
# 16. MAIN EXECUTION
# ==================================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=["pilot", "full"],
        default="pilot"
    )

    parser.add_argument(
        "--model",
        choices=[
            "resnet50",
            "efficientnet_b0",
            "efficientnet_b3",
            "all"
        ],
        default="all"
    )

    parser.add_argument(
        "--compare-only",
        action="store_true"
    )

    args = parser.parse_args()

    output_root = (
        OUTPUT_ROOT / args.mode
    )

    output_root.mkdir(
        parents=True,
        exist_ok=True
    )

    print("=" * 70)

    print("MEDIGUARD AI")

    print(
        "STAGE 09C-1 - VISUAL MODEL COMPARISON"
    )

    print("=" * 70)

    print(f"Device: {DEVICE}")

    print(f"Mode: {args.mode}")

    print(f"Selected model: {args.model}")

    if args.compare_only:

        compare_models(output_root)

        return

    dataset = load_medicine_dataset()

    reference = load_reference_images(
        dataset
    )

    development = load_development_images(
        reference
    )

    if args.mode == "pilot":

        # All 168 reference medicines are retained.
        # Only the query photographs are sampled.

        samples = []

        counts = {
            "known_medicines": 10,
            "unknown_medicines": 3,
            "non_medicines": 3
        }

        for category, count in counts.items():

            subset = development[
                development["category"]
                == category
            ]

            samples.append(
                subset.sample(
                    n=count,
                    random_state=42
                )
            )

        development = pd.concat(
            samples,
            ignore_index=True
        )

    development = development.reset_index(
        drop=True
    )

    save_csv(
        reference,
        output_root / "reference_manifest.csv"
    )

    save_csv(
        development,
        output_root / "development_manifest.csv"
    )

    print(
        f"Reference images: {len(reference)}"
    )

    print(
        f"Development photographs: "
        f"{len(development)}"
    )

    selected_models = (
        list(MODELS)
        if args.model == "all"
        else [args.model]
    )

    for model_name in selected_models:

        run_model(
            model_name,
            reference,
            development,
            output_root,
            args.mode
        )

    compare_models(output_root)


if __name__ == "__main__":

    main()
