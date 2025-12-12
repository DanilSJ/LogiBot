import httpx
from config import API


async def create_user():
    async with httpx.AsyncClient() as client:
        response = await client.post(f"{API}/api/v1/products/?skip=0&limit=100")
        return response.json()
