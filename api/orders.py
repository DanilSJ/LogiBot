import httpx
from config import API
from .users import check_user
from faststream.rabbit import RabbitBroker
import os


async def create_order(
    telegram_id: int,
    address: str,
    product_id: int,
):
    async with httpx.AsyncClient() as client:
        response = await check_user(str(telegram_id))

        response = await client.post(
            f"{API}/api/v1/orders/",
            json={
                "status": "Новый",
                "address": address,
                "courier": None,
                "customer": response.json()["id"],
                "product": product_id,
            },
        )
        print(response.json())
        print(response.status_code)

        # Отправка сообщения в RabbitMQ
        broker = RabbitBroker()
        await broker.connect()
        await broker.publish(
            {
                "telegram_id": telegram_id,
                "address": address,
                "customer": response.json()["id"],
                "product_id": product_id,
                "status": "created",
            },
            routing_key="order_created",
        )
        await broker.stop()

        return response.status_code
