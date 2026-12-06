
from pathlib import Path

import cv2
import numpy as np


MAX_PIXELS = 25_000_000
MAX_DIMENSION = 2400


def preprocess_prescription(image_path):

    path = Path(image_path)

    if not path.is_file():
        raise FileNotFoundError("Prescription image not found")

    image = cv2.imdecode(
        np.fromfile(str(path), dtype=np.uint8),
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise ValueError("Invalid prescription image")

    height, width = image.shape[:2]

    if height * width > MAX_PIXELS:
        raise ValueError("Image resolution is too large")

    if max(height, width) > MAX_DIMENSION:

        scale = MAX_DIMENSION / max(height, width)

        image = cv2.resize(
            image,
            (
                max(1, int(width * scale)),
                max(1, int(height * scale))
            ),
            interpolation=cv2.INTER_AREA
        )

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    )

    enhanced = clahe.apply(gray)

    enhanced = cv2.cvtColor(
        enhanced,
        cv2.COLOR_GRAY2BGR
    )

    return {
        "original": image,
        "enhanced": enhanced
    }
