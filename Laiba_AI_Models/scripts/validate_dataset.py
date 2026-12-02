
from pathlib import Path
import pandas as pd
from PIL import Image
import hashlib

ROOT = Path(__file__).resolve().parents[2]

EXCEL_PATH = (
    ROOT / "Hamza_Backend" / "datasets"
    / "MediGuard_AI_Dataset_V12.xlsx"
)

IMAGE_DIR = (
    ROOT / "Laiba_AI_Models" / "datasets"
    / "medicine_images"
)

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".jfif"}

df = pd.read_excel(EXCEL_PATH, sheet_name="Medicines")
df.columns = df.columns.str.strip().str.lower()

ids = df["drug_id"].dropna().astype(str).str.strip()
expected_ids = set(ids)

folders = {
    p.name: p for p in IMAGE_DIR.iterdir()
    if p.is_dir() and p.name.startswith("PK-MED-")
}

actual_ids = set(folders)

missing = expected_ids - actual_ids
extra = actual_ids - expected_ids

corrupted = []
duplicates = []
empty_folders = []
hashes = {}
valid_images = 0
covered_ids = set()

for drug_id, folder in folders.items():
    images = [
        p for p in folder.rglob("*")
        if p.is_file() and p.suffix.lower() in EXTENSIONS
    ]

    if not images:
        empty_folders.append(drug_id)

    for path in images:
        try:
            with Image.open(path) as img:
                img.verify()

            valid_images += 1
            covered_ids.add(drug_id)

            file_hash = hashlib.sha256(
                path.read_bytes()
            ).hexdigest()

            if file_hash in hashes:
                duplicates.append(
                    (str(path), str(hashes[file_hash]))
                )
            else:
                hashes[file_hash] = path

        except Exception:
            corrupted.append(str(path))

print("\n===== MEDIGUARD DATASET VALIDATION =====")
print("Total medicine records:", len(df))
print("Unique medicine IDs:", len(expected_ids))
print("Duplicate medicine IDs:", ids.duplicated().sum())
print("Image folders:", len(actual_ids))
print("Valid images:", valid_images)
print("Missing folders:", len(missing))
print("Extra folders:", len(extra))
print("Corrupted images:", len(corrupted))
print("Duplicate images:", len(duplicates))
print("Empty folders:", len(empty_folders))

print("\nMissing medicine IDs:")
print(sorted(missing))

print("\nExtra medicine IDs:")
print(sorted(extra))

print("\nMedicines without valid images:")
print(sorted(expected_ids - covered_ids))

print("\nCorrupted images:")
print(corrupted)

print("\nDuplicate images:")
for duplicate in duplicates:
    print(duplicate)

print("\nEmpty folders:")
print(empty_folders)

coverage = len(expected_ids & covered_ids)

print("\nMedicine image coverage:")
print(f"{coverage}/{len(expected_ids)}")

if expected_ids:
    print(f"Coverage: {coverage / len(expected_ids) * 100:.2f}%")

print("\n===== VALIDATION COMPLETE =====")
