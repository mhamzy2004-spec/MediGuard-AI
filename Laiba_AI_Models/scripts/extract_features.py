
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from torchvision import models, transforms
from PIL import Image

# ==============================
# PATH CONFIGURATION
# ==============================

ROOT = Path(__file__).resolve().parents[1]

MAPPING_PATH = (
    ROOT / "datasets" / "processed_images"
    / "image_mapping.csv"
)

OUTPUT_DIR = ROOT / "datasets" / "features"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==============================
# LOAD PRETRAINED RESNET50
# ==============================

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

print("Using device:", device)
print("Loading pretrained ResNet50...")

weights = models.ResNet50_Weights.DEFAULT

model = models.resnet50(weights=weights)

# Remove final classification layer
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
# LOAD IMAGE MAPPING
# ==============================

df = pd.read_csv(MAPPING_PATH)

features = []
metadata = []
failed = []

print("\n===== FEATURE EXTRACTION =====")

# ==============================
# EXTRACT FEATURES
# ==============================

for _, row in df.iterrows():

    drug_id = row["drug_id"]
    image_path = ROOT / row["resnet_image"]

    try:

        with Image.open(image_path) as img:
            image = img.convert("RGB")

        tensor = transform(image)
        tensor = tensor.unsqueeze(0).to(device)

        with torch.inference_mode():
            vector = model(tensor)

        vector = vector.cpu().numpy().flatten()

        # L2 normalization for cosine similarity
        norm = np.linalg.norm(vector)

        if norm == 0 or not np.isfinite(vector).all():
            raise ValueError("Invalid feature vector")

        vector = vector / norm

        feature_index = len(features)

        features.append(vector.astype(np.float32))

        metadata.append({
            "feature_index": feature_index,
            "drug_id": drug_id,
            "image_type": row["image_type"],
            "original_image": row["original_image"],
            "resnet_image": row["resnet_image"]
        })

        print(
            f"Extracted: {drug_id} "
            f"| Features: {len(vector)}"
        )

    except Exception as error:

        failed.append({
            "drug_id": drug_id,
            "error": str(error)
        })

        print(f"Failed: {drug_id}: {error}")

# ==============================
# SAVE FEATURES
# ==============================

if not features:
    raise RuntimeError("No features extracted.")

feature_array = np.stack(features)

np.save(
    OUTPUT_DIR / "resnet50_features.npy",
    feature_array
)

pd.DataFrame(metadata).to_csv(
    OUTPUT_DIR / "feature_metadata.csv",
    index=False
)

pd.DataFrame(
    failed,
    columns=["drug_id", "error"]
).to_csv(
    OUTPUT_DIR / "failed_features.csv",
    index=False
)

# ==============================
# FINAL SUMMARY
# ==============================

print("\n===== FEATURE EXTRACTION SUMMARY =====")

print("Total reference images:", len(df))
print("Successfully extracted:", len(features))
print("Failed images:", len(failed))
print("Feature dimensions:", feature_array.shape[1])
print("Feature matrix shape:", feature_array.shape)

print(
    "Unique medicines:",
    len({r["drug_id"] for r in metadata})
)

print("\nSaved files:")
print(OUTPUT_DIR / "resnet50_features.npy")
print(OUTPUT_DIR / "feature_metadata.csv")
print(OUTPUT_DIR / "failed_features.csv")

print("\n===== FEATURE EXTRACTION COMPLETE =====")
