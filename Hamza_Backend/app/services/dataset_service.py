
from functools import lru_cache

from openpyxl import load_workbook

from app.core.config import MEDICINE_DATASET_PATH

from app.schemas.recognition import (
    DatasetMedicineResponse
)


def clean_text(value):

    if value is None:
        return None

    value = str(value).strip()

    return value or None


@lru_cache(maxsize=1)
def load_medicine_dataset():

    if not MEDICINE_DATASET_PATH.is_file():
        raise FileNotFoundError(
            "Medicine dataset is unavailable"
        )

    workbook = load_workbook(
        MEDICINE_DATASET_PATH,
        read_only=True,
        data_only=True
    )

    try:

        worksheet = workbook["Medicines"]

        rows = worksheet.iter_rows(values_only=True)

        headers = next(rows)

        required_columns = {
            "drug_id",
            "medicine_name",
            "proposed_rxcui",
            "verification_status",
            "rxnorm_match_status"
        }

        if not required_columns.issubset(set(headers)):
            raise ValueError("Invalid medicine dataset columns")

        medicines = {}

        for row in rows:

            record = dict(zip(headers, row))

            drug_id = clean_text(record.get("drug_id"))

            if not drug_id:
                continue

            if drug_id in medicines:
                raise ValueError("Duplicate medicine ID")

            medicine = DatasetMedicineResponse(
                drug_id=drug_id,
                medicine_name=clean_text(
                    record.get("medicine_name")
                ),
                generic_name=clean_text(
                    record.get("generic_name")
                ),
                brand_name=clean_text(
                    record.get("brand_name")
                ),
                active_ingredient=clean_text(
                    record.get("active_ingredient")
                ),
                strength=clean_text(
                    record.get("strength")
                ),
                dosage_form=clean_text(
                    record.get("dosage_form")
                ),
                manufacturer=clean_text(
                    record.get("manufacturer")
                ),
                disease_category=clean_text(
                    record.get("disease_category")
                ),
                proposed_rxcui=clean_text(
                    record.get("proposed_rxcui")
                ),
                source=clean_text(
                    record.get("source")
                ),
                is_active=(
                    str(record.get("is_active"))
                    .strip().lower() in {"true", "1"}
                ),
                verification_status=clean_text(
                    record.get("verification_status")
                ),
                rxnorm_match_status=clean_text(
                    record.get("rxnorm_match_status")
                )
            )

            medicines[drug_id] = medicine

        return medicines

    finally:
        workbook.close()


def get_medicine_by_drug_id(drug_id: str):

    medicines = load_medicine_dataset()

    return medicines.get(drug_id)
