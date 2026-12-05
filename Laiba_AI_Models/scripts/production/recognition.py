"""MediGuard AI - safe medicine recognition interface."""

from threading import RLock
from persistent_recognition import RecognitionService
from safety_rules import assess_safety


class MediGuardAI:

    def __init__(self):
        self.service = RecognitionService()
        self.lock = RLock()

    def recognize_medicine(self, image_path):
        with self.lock:
            try:
                raw = self.service.recognize(image_path)
                result = assess_safety(raw)

                # Missing brand evidence does not prove
                # that a medicine is outside the dataset.
                if "BRAND_NOT_CONFIRMED" in result["reasons"]:
                    result["status"] = "UNCERTAIN"

                return {
                    "status": result["status"],
                    "medicine_id": result["medicine_id"],
                    "accepted": False,
                    "verified": False,
                    "confirmation_required": True,
                    "reasons": result["reasons"],
                    "model_version": "I03"
                }

            except Exception:
                self.service.close()
                raise

    def close(self):
        with self.lock:
            self.service.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
