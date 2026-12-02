
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import torch

from torchvision import models, transforms
from PIL import Image, ImageOps

# ==============================
# PATH CONFIGURATION
# ==============================

ROOT = Path(__file__).resolve().parents[1]

FEATURE_DIR = ROOT / "datasets" / "features"

FEATURE_PATH = (
    FEATURE_DIR / "resnet50_features.npy"
)

METADATA_PATH = (
    FEATURE_DIR / "feature_metadata.csv"
)

# ==============================
# LOAD REFERENCE DATABASE
# ==============================

reference_features = np.load(
    FEATURE_PATH, allow_pickle=False
)

metadata = pd.read_csv(METADATA_PATH)

if reference_features.shape != (len(metadata), 2048):
    raise ValueError("Feature and metadata mismatch")

if metadata["feature_index"].tolist() != list(
    range(len(metadata))
):
    raise ValueError("Invalid feature index order")

if not np.isfinite(reference_features).all():
    raise ValueError("Invalid reference features")

# ==============================
# LOAD RESNET50
# ==============================

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

print("Using device:", device)
print("Loading ResNet50...")

weights = models.ResNet50_Weights.DEFAULT

model = models.resnet50(weights=weights)
model.fc = torch.nn.Identity()

model = model.to(device)
model.eval()

# ==============================
# IMAGE NORMALIZATION
# ==============================

transform = transforms.Compose([
    transforms.ToTensor(),

    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

# ==============================
# PREPROCESS INPUT IMAGE
# ==============================

def preprocess_image(image_path):

    with Image.open(image_path) as original:

        image = ImageOps.exif_transpose(original)

        rgba = image.convert("RGBA")

        background = Image.new(
            "RGBA", rgba.size, "white"
        )

        background.alpha_composite(rgba)

        image = background.convert("RGB")

    image = ImageOps.pad(
        image,
        (224, 224),
        method=Image.Resampling.LANCZOS,
        color=(255, 255, 255),
        centering=(0.5, 0.5)
    )

    return image

# ==============================
# EXTRACT INPUT FEATURES
# ==============================

def extract_features(image_path):

    image = preprocess_image(image_path)

    tensor = transform(image)
    tensor = tensor.unsqueeze(0).to(device)

    with torch.inference_mode():
        vector = model(tensor)

    vector = vector.cpu().numpy().flatten()

    norm = np.linalg.norm(vector)

    if norm == 0 or not np.isfinite(vector).all():
        raise ValueError("Invalid feature vector")

    return vector / norm

# ==============================
# MEDICINE RECOGNITION
# ==============================

def recognize_medicine(image_path, top_k=5):

    query_features = extract_features(image_path)

    # Both vectors are L2-normalized.
    # Dot product gives cosine similarity.

    similarities = np.dot(
        reference_features,
        query_features
    )

    similarities = np.clip(
        similarities, -1.0, 1.0
    )

    top_indices = np.argsort(
        similarities
    )[::-1][:top_k]

    results = []

    for rank, index in enumerate(top_indices, 1):

        row = metadata.iloc[index]

        results.append({
            "rank": rank,
            "drug_id": row["drug_id"],
            "similarity": float(similarities[index]),
            "reference_image": row["original_image"]
        })

    return results

# ==============================
# COMMAND LINE EXECUTION
# ==============================

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="MediGuard Medicine Recognition"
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

    print("\n===== MEDIGUARD MEDICINE RECOGNITION =====")

    print("Input image:", image_path)
    print("Reference medicines:", len(metadata))

    results = recognize_medicine(image_path)

    print("\nTOP 5 VISUAL MATCHES:\n")

    for result in results:

        print(
            f"Rank {result['rank']}: "
            f"{result['drug_id']} | "
            f"Similarity: "
            f"{result['similarity']:.4f}"
        )

    best = results[0]

    print("\n===== BEST VISUAL CANDIDATE =====")

    print("Drug ID:", best["drug_id"])
    print(
        "Similarity:",
        round(best["similarity"], 4)
    )

    print(
        "Reference image:",
        best["reference_image"]
    )

    print(
        "Verification status: "
        "UNVERIFIED - OCR required"
    )

    print("\n===== RECOGNITION COMPLETE =====")
