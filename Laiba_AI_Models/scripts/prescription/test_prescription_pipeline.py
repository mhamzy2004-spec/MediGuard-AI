
import unittest

from .prescription_ner import (
    extract_medication_entities
)


class TestPrescriptionNER(unittest.TestCase):

    def setUp(self):

        self.names = (
            "Glucophage",
            "Norvasc",
            "Panadol"
        )

    def extract(self, text):

        return extract_medication_entities(
            [{
                "text": text,
                "confidence": 0.95
            }],
            medicine_names=self.names
        )

    # ==========================================
    # BASIC MEDICAL ENTITY EXTRACTION
    # ==========================================

    def test_medicine_name(self):

        result = self.extract(
            "Glucophage 500 mg"
        )

        self.assertEqual(
            result["medicines"][0]["medicine_name"],
            "Glucophage"
        )

    def test_strength(self):

        result = self.extract(
            "Norvasc 5 mg"
        )

        self.assertEqual(
            result["medicines"][0]["strength"],
            "5 mg"
        )

    def test_dosage(self):

        result = self.extract(
            "Glucophage 500 mg 1 tablet"
        )

        self.assertEqual(
            result["medicines"][0]["dosage"],
            "1 tablet"
        )

    def test_frequency(self):

        result = self.extract(
            "Panadol 500 mg twice daily"
        )

        self.assertEqual(
            result["medicines"][0]["frequency"],
            "twice daily"
        )

    def test_duration(self):

        result = self.extract(
            "Panadol 500 mg for 7 days"
        )

        self.assertEqual(
            result["medicines"][0]["duration"],
            "for 7 days"
        )

    def test_instructions(self):

        result = self.extract(
            "Glucophage 500 mg after meals"
        )

        self.assertEqual(
            result["medicines"][0]["instructions"],
            "after meals"
        )

    # ==========================================
    # MISSING AND INVALID INPUT TESTS
    # ==========================================

    def test_missing_fields(self):

        result = self.extract("Norvasc")

        medicine = result["medicines"][0]

        self.assertIsNone(medicine["dosage"])
        self.assertIsNone(medicine["frequency"])
        self.assertIsNone(medicine["duration"])

    def test_unknown_medicine(self):

        result = self.extract(
            "UnknownMedicine 100 mg"
        )

        self.assertEqual(
            result["medicines"],
            []
        )

        self.assertTrue(
            result["unmatched_lines"]
        )

    def test_empty_text(self):

        result = self.extract("")

        self.assertEqual(
            result["medicines"],
            []
        )

    # ==========================================
    # SAFETY AND AMBIGUITY TESTS
    # ==========================================

    def test_verification_protection(self):

        result = self.extract(
            "Norvasc 10 mg"
        )

        medicine = result["medicines"][0]

        self.assertEqual(
            medicine["verification_status"],
            "pending"
        )

        self.assertTrue(
            medicine["review_required"]
        )

    def test_ambiguous_medicines(self):

        result = self.extract(
            "Norvasc and Panadol 5 mg"
        )

        self.assertEqual(
            result["medicines"],
            []
        )

        self.assertTrue(
            result["unmatched_lines"]
        )

    def test_ambiguous_strength(self):

        result = self.extract(
            "Norvasc 5 mg or 10 mg"
        )

        self.assertIsNone(
            result["medicines"][0]["strength"]
        )

    def test_multiple_medication_lines(self):

        result = extract_medication_entities(
            [
                {
                    "text": "Norvasc 5 mg",
                    "confidence": 0.95
                },
                {
                    "text": "Glucophage 500 mg",
                    "confidence": 0.93
                }
            ],
            medicine_names=self.names
        )

        self.assertEqual(
            len(result["medicines"]),
            2
        )

    # ==========================================
    # NEW: UNKNOWN MEDICINE FALLBACK TESTS
    # ==========================================

    def test_outside_dictionary_medicine(self):

        result = self.extract(
            "1. ExampleMed 500 mg "
            "1 tablet twice daily"
        )

        self.assertEqual(
            len(result["medicines"]),
            1
        )

        medicine = result["medicines"][0]

        self.assertEqual(
            medicine["medicine_name"],
            "ExampleMed"
        )

        self.assertEqual(
            medicine["match_status"],
            "UNMATCHED_CANDIDATE"
        )

        self.assertEqual(
            medicine["strength"],
            "500 mg"
        )

        self.assertEqual(
            medicine["dosage"],
            "1 tablet"
        )

        self.assertEqual(
            medicine["frequency"],
            "twice daily"
        )

        self.assertTrue(
            medicine["review_required"]
        )

    def test_known_dictionary_status(self):

        result = self.extract(
            "Norvasc 5 mg"
        )

        self.assertEqual(
            result["medicines"][0]["match_status"],
            "LOCAL_DICTIONARY_MATCH"
        )

    def test_non_medication_text(self):

        result = self.extract(
            "Patient: Test Patient"
        )

        self.assertEqual(
            result["medicines"],
            []
        )

    def test_unknown_without_instructions(self):

        result = self.extract(
            "ExampleMed 500 mg"
        )

        self.assertEqual(
            result["medicines"],
            []
        )

        self.assertTrue(
            result["unmatched_lines"]
        )

    def test_unknown_candidate_not_verified(self):

        result = self.extract(
            "ExampleMed 500 mg "
            "1 tablet once daily"
        )

        medicine = result["medicines"][0]

        self.assertEqual(
            medicine["verification_status"],
            "pending"
        )

        self.assertTrue(
            medicine["review_required"]
        )

        self.assertEqual(
            medicine["match_status"],
            "UNMATCHED_CANDIDATE"
        )

    # ==========================================
    # NEW: PANADOL REGRESSION TEST
    # ==========================================

    def test_panadol_outside_dictionary(self):

        result = extract_medication_entities(
            [{
                "text": (
                    "3. Panadol 500 mg "
                    "1 tablet twice daily "
                    "for 3 days"
                ),
                "confidence": 0.9804
            }],
            medicine_names=(
                "Glucophage",
                "Norvasc"
            )
        )

        self.assertEqual(
            len(result["medicines"]),
            1
        )

        medicine = result["medicines"][0]

        self.assertEqual(
            medicine["medicine_name"],
            "Panadol"
        )

        self.assertEqual(
            medicine["strength"],
            "500 mg"
        )

        self.assertEqual(
            medicine["dosage"],
            "1 tablet"
        )

        self.assertEqual(
            medicine["frequency"],
            "twice daily"
        )

        self.assertEqual(
            medicine["duration"],
            "for 3 days"
        )

        self.assertEqual(
            medicine["match_status"],
            "UNMATCHED_CANDIDATE"
        )

        self.assertEqual(
            medicine["verification_status"],
            "pending"
        )

        self.assertTrue(
            medicine["review_required"]
        )

    # ==========================================
    # NEW: HEADING FILTERING TEST
    # ==========================================

    def test_non_medication_heading_with_strength(self):

        result = self.extract(
            "Patient 500 mg 1 tablet once daily"
        )

        self.assertEqual(
            result["medicines"],
            []
        )

        self.assertTrue(
            result["unmatched_lines"]
        )

    # ==========================================
    # NEW: MIXED PRESCRIPTION TEST
    # ==========================================

    def test_mixed_known_and_unknown_medicines(self):

        result = extract_medication_entities(
            [
                {
                    "text": (
                        "Glucophage 500 mg "
                        "1 tablet twice daily"
                    ),
                    "confidence": 0.96
                },
                {
                    "text": (
                        "Norvasc 5 mg "
                        "1 tablet once daily"
                    ),
                    "confidence": 0.99
                },
                {
                    "text": (
                        "Panadol 500 mg "
                        "1 tablet twice daily"
                    ),
                    "confidence": 0.98
                }
            ],
            medicine_names=(
                "Glucophage",
                "Norvasc"
            )
        )

        medicines = result["medicines"]

        self.assertEqual(
            len(medicines),
            3
        )

        self.assertEqual(
            medicines[0]["match_status"],
            "LOCAL_DICTIONARY_MATCH"
        )

        self.assertEqual(
            medicines[1]["match_status"],
            "LOCAL_DICTIONARY_MATCH"
        )

        self.assertEqual(
            medicines[2]["match_status"],
            "UNMATCHED_CANDIDATE"
        )

        for medicine in medicines:

            self.assertEqual(
                medicine["verification_status"],
                "pending"
            )

            self.assertTrue(
                medicine["review_required"]
            )


if __name__ == "__main__":
    unittest.main()
