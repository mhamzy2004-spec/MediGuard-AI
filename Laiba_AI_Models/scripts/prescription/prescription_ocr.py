
from functools import lru_cache
from threading import Lock

from paddleocr import PaddleOCR

from .preprocess_prescription import preprocess_prescription


_ocr_lock = Lock()


@lru_cache(maxsize=1)
def get_ocr_engine():

    return PaddleOCR(
        use_angle_cls=True,
        lang="en",
        use_gpu=False,
        show_log=False
    )


def extract_lines(engine, image):

    result = engine.ocr(
        image,
        cls=True
    )

    lines = []

    if not result:
        return lines

    for page in result:

        if not page:
            continue

        for item in page:

            box, recognition = item
            text, confidence = recognition

            text = str(text).strip()

            if not text:
                continue

            lines.append({
                "text": text,
                "confidence": round(
                    float(confidence), 4
                ),
                "bounding_box": [
                    [float(x), float(y)]
                    for x, y in box
                ]
            })

    return lines


def extract_prescription_text(image_path):

    images = preprocess_prescription(
        image_path
    )

    with _ocr_lock:

        engine = get_ocr_engine()

        lines = extract_lines(
            engine,
            images["original"]
        )

        method = "original"

        if not lines:

            lines = extract_lines(
                engine,
                images["enhanced"]
            )

            method = "enhanced"

    full_text = "\n".join(
        line["text"] for line in lines
    )

    average_confidence = (
        sum(
            line["confidence"]
            for line in lines
        ) / len(lines)
        if lines else 0.0
    )

    return {
        "status": (
            "TEXT_EXTRACTED"
            if lines else "NO_TEXT"
        ),
        "raw_text": full_text,
        "lines": lines,
        "average_confidence": round(
            average_confidence, 4
        ),
        "preprocessing_method": method,
        "ocr_engine": "PaddleOCR"
    }
