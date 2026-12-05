# MediGuard AI - Medicine Recognition Module

## Developer
Laiba Batool - AI/ML Development

## Overview
The medicine recognition module identifies medicine packaging
using visual similarity, OCR, medicine text matching,
ingredient-aware ranking and safety assessment.

## Final Architecture
- ResNet50
- EfficientNet-B0
- EfficientNet-B3
- DINOv2 Small
- PaddleOCR
- EasyOCR
- RapidFuzz
- I03 Hybrid Ranking
- Safety Assessment
- Persistent Multiprocessing Workers

## Dataset
- 168 reference medicines
- Four visual feature banks
- Medicine packaging images
- Medicine name, ingredient, strength and dosage-form matching

The medicine information workbook is located at:

Hamza_Backend/datasets/MediGuard_AI_Dataset_V12.xlsx

## Environment
Python 3.11.9
CPU-based inference

Create a separate AI virtual environment from the repository root:

python -m venv .venv_ai

Activate on Windows:

.\.venv_ai\Scripts\Activate.ps1

Install the recorded dependencies:

python -m pip install -r Laiba_AI_Models/requirements_production.txt --extra-index-url https://download.pytorch.org/whl/cpu

python -m pip check

The requirements file is a snapshot of the tested development
environment. Installation on a fresh computer must be validated.

## Model Weights
Pretrained model weights are not committed to GitHub.
Initial setup requires internet access and sufficient disk space.

Required pretrained models:
- Torchvision ResNet50
- Torchvision EfficientNet-B0
- Torchvision EfficientNet-B3
- facebook/dinov2-small
- PaddleOCR English models
- EasyOCR English models

Initialize the EasyOCR cache before recognition:

python -c "import easyocr; easyocr.Reader(['en'], gpu=False, download_enabled=True)"

## Production Entry Point

Laiba_AI_Models/scripts/production/recognition.py

## Python Integration Example

Run from the repository root using the AI environment.

Save the following example as a Python script:

    import sys
    from pathlib import Path
    from multiprocessing import freeze_support

    sys.path.insert(
        0,
        str(Path("Laiba_AI_Models/scripts/production").resolve())
    )

    from recognition import MediGuardAI

    if __name__ == "__main__":
        freeze_support()

        with MediGuardAI() as ai:
            result = ai.recognize_medicine("medicine_image.jpeg")
            print(result)

Replace medicine_image.jpeg with an actual image path.

## Recognition Response

The production interface returns:
- status
- medicine_id
- accepted
- verified
- confirmation_required
- reasons
- model_version

Possible recognition outcomes include:
- CANDIDATE_IDENTIFIED
- UNCERTAIN
- UNKNOWN_OR_UNSUPPORTED

Recognition results are not automatically verified.
Human confirmation is required.

## Backend Integration

Proposed endpoint:

POST /medicines/recognize

The backend should:
1. Authenticate the requesting user.
2. Validate the uploaded image.
3. Send the image to the AI recognition service.
4. Receive the structured recognition response.
5. Retrieve medicine details when a candidate ID is available.
6. Return the result to Flutter.
7. Remove temporary uploaded files.

Use one persistent AI service instance per process.
Avoid initializing models for every request.
Run blocking inference outside the asynchronous event loop.
Start with a single AI worker process.
Close the recognition service during application shutdown.

## Flutter Integration

The mobile application should:
1. Capture or select a medicine packaging image.
2. Upload the image through the authenticated backend API.
3. Display a processing indicator.
4. Display candidate medicine information when available.
5. Request human confirmation.
6. Display appropriate messages for uncertain or unknown results.

Do not automatically mark medication as taken or verified
based on the AI prediction.

## Evaluation Results

Development evaluation:
- Images: 70
- Correct top-1 predictions: 56
- Top-1 accuracy: 80.00%
- Top-5 accuracy: 81.43%

Independent evaluation:
- Known medicine images: 27
- Correct top-1 predictions: 27
- Top-1 accuracy: 100% on this limited sample
- Unknown medicine images: 2

Safety evaluation:
- Known medicine candidates displayed: 11
- Correct displayed candidates: 11
- Known medicine results withheld: 16
- Unknown medicine results withheld: 2
- Known medicine candidate coverage: 40.74%
- Automatically accepted results: 0
- Automatically verified results: 0

Performance benchmark:
- Images: 8
- Cold inference: 41.532 seconds
- Mean warm inference: 9.918 seconds
- Prediction parity: 8/8
- Top-5 ranking parity: 8/8

Performance measurements are specific to the development laptop.

## Limitations
- One reference packaging image per medicine.
- Limited independent evaluation sample.
- Loose pill recognition is not currently supported.
- Packaging changes and poor image quality may affect recognition.
- Final non-medicine rejection requires further validation.
- Peak memory consumption has not been measured.
- Fresh-machine deployment has not been validated.
- Clinical safety and diagnostic validity have not been established.
- Backend and Flutter recognition integration remains pending.

The system is an academic medicine recognition prototype.
It must not be used as the sole basis for medication decisions.

## Integration Status
AI recognition implementation: Completed
Local integration smoke test: Passed
Backend recognition API: Pending
Flutter recognition integration: Pending
End-to-end system testing: Pending
