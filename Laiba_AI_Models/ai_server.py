from io import BytesIO

from Laiba_AI_Models.scripts.prescription.prescription_pipeline import (
    extract_prescription
)
import sys
import tempfile
import logging

from pathlib import Path
from contextlib import asynccontextmanager
from threading import Lock

from fastapi import FastAPI, UploadFile, File, HTTPException
from starlette.concurrency import run_in_threadpool
from PIL import Image, UnidentifiedImageError


ROOT = Path(__file__).resolve().parent

sys.path.insert(
    0,
    str(ROOT / "scripts" / "production")
)

from recognition import MediGuardAI  # pyright: ignore[reportMissingImports]


logger = logging.getLogger(__name__)

MAX_IMAGE_SIZE = 10 * 1024 * 1024
MAX_PIXELS = 25_000_000

inference_lock = Lock()


@asynccontextmanager
async def lifespan(app: FastAPI):

    app.state.ai = MediGuardAI()

    try:
        yield

    finally:
        await run_in_threadpool(app.state.ai.close)


app = FastAPI(
    title="MediGuard Internal AI Service",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "service": "MediGuard AI",
        "model_version": "I03"
    }


def run_recognition(image_path):

    try:
        result = app.state.ai.recognize_medicine(
            str(image_path)
        )

        result["accepted"] = False
        result["verified"] = False
        result["confirmation_required"] = True

        return result

    finally:
        inference_lock.release()


@app.post("/recognize")
async def recognize(
    file: UploadFile = File(...)
):

    try:

        if file.content_type not in {
            "image/jpeg",
            "image/png"
        }:
            raise HTTPException(
                status_code=415,
                detail="Only JPEG and PNG images are supported"
            )

        content = await file.read(MAX_IMAGE_SIZE + 1)

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Empty image"
            )

        if len(content) > MAX_IMAGE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Image exceeds 10 MB limit"
            )

        with tempfile.TemporaryDirectory() as temp_dir:

            image_path = Path(temp_dir) / "upload"

            image_path.write_bytes(content)

            try:

                with Image.open(image_path) as image:

                    image_format = image.format

                    if image_format not in {"JPEG", "PNG"}:
                        raise HTTPException(
                            status_code=415,
                            detail="Unsupported image format"
                        )

                    if image.width * image.height > MAX_PIXELS:
                        raise HTTPException(
                            status_code=413,
                            detail="Image resolution is too large"
                        )

                    image.verify()

                with Image.open(image_path) as image:
                    image.load()

            except (
                UnidentifiedImageError,
                OSError,
                ValueError,
                Image.DecompressionBombError
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Invalid or corrupted image"
                )

            suffix = (
                ".jpg" if image_format == "JPEG"
                else ".png"
            )

            validated_path = image_path.with_suffix(suffix)
            image_path.rename(validated_path)

            if not inference_lock.acquire(blocking=False):
                raise HTTPException(
                    status_code=503,
                    detail="AI service is busy. Please retry."
                )

            try:

                result = await run_in_threadpool(
                    run_recognition,
                    validated_path
                )

                return result

            except Exception:

                logger.exception("AI recognition failed")

                raise HTTPException(
                    status_code=500,
                    detail="Medicine recognition failed"
                )

    finally:
        await file.close()

# ==========================================
# PRESCRIPTION OCR + NER ENDPOINT
# ==========================================

def run_prescription_extraction(image_path):

    if not inference_lock.acquire(blocking=False):

        raise HTTPException(
            status_code=503,
            detail="AI service is busy. Please retry."
        )

    try:

        result = extract_prescription(
            str(image_path)
        )

        result["verified"] = False
        result["review_required"] = True

        return result

    finally:

        inference_lock.release()


@app.post("/extract-prescription")
async def extract_prescription_endpoint(
    file: UploadFile = File(...)
):

    try:

        if file.content_type not in {
            "image/jpeg",
            "image/png"
        }:

            raise HTTPException(
                status_code=415,
                detail="Only JPEG and PNG images are supported"
            )

        content = await file.read(
            MAX_IMAGE_SIZE + 1
        )

        if not content:

            raise HTTPException(
                status_code=400,
                detail="Empty prescription image"
            )

        if len(content) > MAX_IMAGE_SIZE:

            raise HTTPException(
                status_code=413,
                detail="Image exceeds 10 MB limit"
            )

        try:

            with Image.open(BytesIO(content)) as image:

                image_format = image.format

                if image_format not in {
                    "JPEG",
                    "PNG"
                }:

                    raise HTTPException(
                        status_code=415,
                        detail="Unsupported image format"
                    )

                expected_content_type = (
                    "image/jpeg"
                    if image_format == "JPEG"
                    else "image/png"
                )

                if file.content_type != expected_content_type:

                    raise HTTPException(
                        status_code=415,
                        detail="Image content type mismatch"
                    )

                if image.width * image.height > MAX_PIXELS:

                    raise HTTPException(
                        status_code=413,
                        detail="Image resolution is too large"
                    )

                image.verify()

            with Image.open(BytesIO(content)) as image:

                image.load()

        except (
            UnidentifiedImageError,
            OSError,
            ValueError,
            Image.DecompressionBombError
        ):

            raise HTTPException(
                status_code=400,
                detail="Invalid or corrupted prescription image"
            )

        suffix = (
            ".jpg"
            if image_format == "JPEG"
            else ".png"
        )

        with tempfile.TemporaryDirectory() as temp_dir:

            image_path = (
                Path(temp_dir)
                / f"prescription{suffix}"
            )

            image_path.write_bytes(content)

            try:

                result = await run_in_threadpool(
                    run_prescription_extraction,
                    image_path
                )

                return result

            except HTTPException:

                raise

            except Exception:

                logger.error(
                    "Prescription extraction failed"
                )

                raise HTTPException(
                    status_code=500,
                    detail="Prescription extraction failed"
                )

    finally:

        await file.close()
