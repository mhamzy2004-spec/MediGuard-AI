
from pathlib import Path
from PIL import Image, ImageOps
import pandas as pd

# ==============================
# DIRECTORY CONFIGURATION
# ==============================

ROOT = Path(__file__).resolve().parents[1]

SOURCE_DIR = ROOT / "datasets" / "medicine_images"
OUTPUT_DIR = ROOT / "datasets" / "processed_images"

OCR_DIR = OUTPUT_DIR / "ocr"
MODEL_DIR = OUTPUT_DIR / "resnet50"

OCR_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp", ".jfif"
}

MODEL_SIZE = (224, 224)

records = []
failed = []

# ==============================
# IMAGE PREPROCESSING
# ==============================

def prepare_rgb(image):
    image = ImageOps.exif_transpose(image)

    # Preserve transparent images on a white background
    rgba = image.convert("RGBA")
    background = Image.new(
        "RGBA", rgba.size, "white"
    )
    background.alpha_composite(rgba)

    return background.convert("RGB")


def preprocess_ocr(image):
    # Preserve original resolution and packaging text
    return image.copy()


def preprocess_resnet(image):
    # Resize without stretching the medicine packaging
    return ImageOps.pad(
        image,
        MODEL_SIZE,
        method=Image.Resampling.LANCZOS,
        color=(255, 255, 255),
        centering=(0.5, 0.5)
    )


# ==============================
# PROCESS ALL MEDICINE IMAGES
# ==============================

print("\n===== MEDIGUARD IMAGE PREPROCESSING =====")

for folder in sorted(SOURCE_DIR.iterdir()):

    if not folder.is_dir():
        continue

    if not folder.name.startswith("PK-MED-"):
        continue

    drug_id = folder.name

    images = sorted([
        p for p in folder.rglob("*")
        if p.is_file()
        and p.suffix.lower() in EXTENSIONS
    ])

    for index, image_path in enumerate(images, 1):

        try:
            with Image.open(image_path) as original:
                image = prepare_rgb(original)

            original_width, original_height = image.size

            image_type = image_path.parent.name

            if image_type == drug_id:
                image_type = "unknown"

            filename = (
                f"{drug_id}_{image_type}_{index:03d}.png"
            )

            # Create output folders
            ocr_folder = OCR_DIR / drug_id
            model_folder = MODEL_DIR / drug_id

            ocr_folder.mkdir(
                parents=True, exist_ok=True
            )

            model_folder.mkdir(
                parents=True, exist_ok=True
            )

            ocr_path = ocr_folder / filename
            model_path = model_folder / filename

            # Save OCR image
            ocr_image = preprocess_ocr(image)
            ocr_image.save(ocr_path)

            # Save ResNet50 image
            model_image = preprocess_resnet(image)
            model_image.save(model_path)

            # Store image-to-medicine mapping
            records.append({
                "drug_id": drug_id,
                "image_type": image_type,
                "original_image": image_path.relative_to(ROOT).as_posix(),
                "ocr_image": ocr_path.relative_to(ROOT).as_posix(),
                "resnet_image": model_path.relative_to(ROOT).as_posix(),
                "original_width": original_width,
                "original_height": original_height,
                "model_width": 224,
                "model_height": 224,
                "status": "processed"
            })

            print(f"Processed: {filename}")

        except Exception as error:
            failed.append({
                "drug_id": drug_id,
                "image": str(image_path),
                "error": str(error)
            })

            print(f"Failed: {image_path.name}")


# ==============================
# SAVE IMAGE MAPPING
# ==============================

mapping = pd.DataFrame(records)

mapping_path = OUTPUT_DIR / "image_mapping.csv"

mapping.to_csv(mapping_path, index=False)

failed_path = OUTPUT_DIR / "failed_images.csv"

pd.DataFrame(
    failed,
    columns=["drug_id", "image", "error"]
).to_csv(failed_path, index=False)

# ==============================
# FINAL REPORT
# ==============================

print("\n===== PREPROCESSING SUMMARY =====")

print("Successfully processed:", len(records))
print("Failed images:", len(failed))
print("OCR images generated:", len(records))
print("ResNet50 images generated:", len(records))

print(
    "Unique medicines:",
    len({r["drug_id"] for r in records})
)

print("\nImage mapping:", mapping_path)
print("Output directory:", OUTPUT_DIR)

print("\n===== PREPROCESSING COMPLETE =====")
