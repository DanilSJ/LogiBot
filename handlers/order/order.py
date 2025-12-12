import httpx
from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardButton, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardMarkup
from aiogram.filters import Command
from config import API
from .schema import Order
from api.orders import create_order
from faststream.rabbit import RabbitBroker

router = Router()

ITEMS_PER_PAGE = 3


async def fetch_products():
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API}/api/v1/products/?skip=0&limit=100")
        response.raise_for_status()
        return response.json()


def get_product_keyboard(products: list, page: int = 0) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    start = page * ITEMS_PER_PAGE
    end = start + ITEMS_PER_PAGE

    for product in products[start:end]:
        builder.button(
            text=product["name"], callback_data=f"select_product:{product['id']}"
        )

    # Пагинация
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(text="⬅️ Назад", callback_data=f"page:{page-1}")
        )
    if end < len(products):
        nav_buttons.append(
            InlineKeyboardButton(text="➡️ Далее", callback_data=f"page:{page+1}")
        )
    if nav_buttons:
        builder.row(*nav_buttons)

    return builder.as_markup()


@router.message(Command("order"))
async def order_start(message: Message, state: FSMContext):
    await message.answer("📦 Оформление нового заказа\n\nЗагружаем список продуктов...")

    products = await fetch_products()
    await state.update_data(products=products)

    keyboard = get_product_keyboard(products, page=0)
    await message.answer("Выберите продукт из списка:", reply_markup=keyboard)
    await state.set_state(Order.name)


@router.callback_query(F.data.startswith("page:"))
async def change_page(callback: CallbackQuery, state: FSMContext):
    page = int(callback.data.split(":")[1])
    data = await state.get_data()
    products = data.get("products", [])

    keyboard = get_product_keyboard(products, page=page)
    await callback.message.edit_reply_markup(reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("select_product:"))
async def handle_selection(callback: CallbackQuery, state: FSMContext):
    product_id = int(callback.data.split(":")[1])
    data = await state.get_data()
    products = data.get("products", [])

    product = next((p for p in products if p["id"] == product_id), None)
    if not product:
        await callback.answer("Ошибка: товар не найден", show_alert=True)
        return

    await state.update_data(product_id=product_id)

    await callback.message.answer(
        f"✅ Вы выбрали: {product['name']}\n\nТеперь отправьте адрес доставки (улица, дом, квартира):"
    )
    await callback.answer()
    await state.set_state(Order.address)


@router.message(Order.address)
async def get_address(message: Message, state: FSMContext):
    user_id = message.from_user.id
    address = message.text

    data = await state.get_data()
    product_id = data.get("product_id")

    if not product_id:
        await message.answer("Ошибка: товар не выбран.")
        return

    await create_order(telegram_id=user_id, address=address, product_id=product_id)

    await message.answer(
        "📬 Заказ успешно передан курьерам!\nОжидайте уведомление о принятии заказа."
    )
    await state.clear()
