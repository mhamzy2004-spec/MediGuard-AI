
import httpx

BASE_URL = "https://rxnav.nlm.nih.gov/REST"


# Search medicine by name
async def search_medicine(name: str):

    async with httpx.AsyncClient(timeout=15.0) as client:

        response = await client.get(
            f"{BASE_URL}/rxcui.json",
            params={"name": name}
        )

        response.raise_for_status()

        data = response.json()

        ids = data.get("idGroup", {}).get(
            "rxnormId", []
        )

        return {
            "medicine_name": name,
            "found": bool(ids),
            "rxcui": ids,
            "source": "RxNorm"
        }


# Retrieve medicine details using RxCUI
async def get_medicine_details(rxcui: str):

    async with httpx.AsyncClient(timeout=15.0) as client:

        response = await client.get(
            f"{BASE_URL}/rxcui/{rxcui}/properties.json"
        )

        response.raise_for_status()

        data = response.json()

        properties = data.get("properties")

        if not properties:
            return None

        return {
            "rxcui": properties.get("rxcui"),
            "medicine_name": properties.get("name"),
            "synonym": properties.get("synonym"),
            "term_type": properties.get("tty"),
            "language": properties.get("language"),
            "suppression_status": properties.get("suppress"),
            "source": "RxNorm"
        }
