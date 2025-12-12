import asyncio
from aiogram import Dispatcher
from handlers.start.start import router as start_router
from handlers.order.order import router as order_router
from config import bot
from faststream.rabbit import RabbitBroker

dp = Dispatcher()


async def rabbitmq_order_taken_consumer():
    broker = RabbitBroker()

    @broker.subscriber("order_taken")
    async def handle_order_taken(msg):
        # Ожидаем, что msg - dict с telegram_id и, возможно, деталями заказа
        telegram_id = msg.get("telegram_id")
        product_id = msg.get("product_id")
        address = msg.get("address")
        # Можно добавить детали заказа в текст
        text = f"🚚 Ваш заказ принят курьером!\nТовар: {product_id}\nАдрес: {address}"
        if telegram_id:
            await bot.send_message(telegram_id, text)

    await broker.start()


async def main():
    dp.include_router(start_router)
    dp.include_router(order_router)

    # Запускаем consumer параллельно с polling
    await asyncio.gather(
        dp.start_polling(bot),
        rabbitmq_order_taken_consumer(),
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Exit")
