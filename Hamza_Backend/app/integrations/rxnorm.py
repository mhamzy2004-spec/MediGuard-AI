
import httpx

BASE_URL = "https://rxnav.nlm.nih.gov/REST"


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
