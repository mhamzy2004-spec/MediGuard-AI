
from pydantic import BaseModel, ConfigDict, Field


class MedicineCreate(BaseModel):

    rxcui: str = Field(pattern=r"^[0-9]{1,30}$")


class MedicineResponse(BaseModel):

    id: int
    rxcui: str | None = None
    medicine_name: str
    generic_name: str | None = None
    source: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
