
import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

JWT_ALGORITHM = os.getenv(
    "JWT_ALGORITHM",
    "HS256"
)

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)


if not JWT_SECRET_KEY or len(JWT_SECRET_KEY) < 64:
    raise RuntimeError(
        "A valid JWT secret key is required"
    )


if JWT_ALGORITHM != "HS256":
    raise RuntimeError(
        "Unsupported JWT algorithm"
    )


if ACCESS_TOKEN_EXPIRE_MINUTES <= 0:
    raise RuntimeError(
        "Invalid token expiration time"
    )
# AI recognition configuration

AI_SERVICE_URL = os.getenv(
    "AI_SERVICE_URL",
    "http://127.0.0.1:8001"
).rstrip("/")

AI_REQUEST_TIMEOUT = float(
    os.getenv("AI_REQUEST_TIMEOUT", "1200")
)

MEDICINE_DATASET_PATH = (
    BASE_DIR / "datasets" / "MediGuard_AI_Dataset_V12.xlsx"
)

MAX_MEDICINE_IMAGE_SIZE = 10 * 1024 * 1024

if AI_REQUEST_TIMEOUT <= 0:
    raise RuntimeError("Invalid AI request timeout")