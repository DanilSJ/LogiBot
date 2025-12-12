import httpx
import asyncio
from config import API


async def create_user(
    username: str,
    password: str,
    email: str,
    phone: str,
    telegram_id: str,
    telegram_username: str,
):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API}/api/v1/users/",
            json={
                "username": username,
                "password": password,
                "email": email,
                "phone": phone,
                "telegram_id": telegram_id,
                "telegram_username": telegram_username,
            },
        )
        return response.status_code


async def check_user(
    telegram_id: str,
):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API}/api/v1/users/{telegram_id}/")
        return response
