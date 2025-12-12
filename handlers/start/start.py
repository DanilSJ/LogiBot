from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from api.users import create_user, check_user
from .schema import User

router = Router()


@router.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await message.answer(
        """
    👋 Добро пожаловать в LogiBot — систему быстрого заказа и отслеживания поставок!

С помощью этого бота вы можете:
📦 Оформить заказ за 1 минуту
🕒 Повторить прошлый заказ в один клик
🚚 Отслеживать статус доставки
📊 Смотреть историю заказов
💬 Связаться с менеджером по любому вопросу

🔻 Чтобы начать, выберите действие из меню или нажмите:
👉 /order — оформить новый заказ
👉 /history — посмотреть прошлые заказы
👉 /support — задать вопрос менеджеру

🛠 В любой момент вы можете вернуться в начало с помощью команды /start."""
    )
    telegram_id = message.from_user.id
    response = await check_user(str(telegram_id))

    if response.status_code == 404:
        await message.answer("Укажите название вашей организации:")
        await state.set_state(User.username)


@router.message(User.username)
async def get_username(message: Message, state: FSMContext):
    await state.update_data(username=message.text)
    await message.answer("Введите пароль:")
    await state.set_state(User.password)


@router.message(User.password)
async def get_password(message: Message, state: FSMContext):
    await state.update_data(password=message.text)
    await message.answer("Введите email:")
    await state.set_state(User.email)


@router.message(User.email)
async def get_email(message: Message, state: FSMContext):
    await state.update_data(email=message.text)
    await message.answer("Введите номер телефона:")
    await state.set_state(User.phone)


@router.message(User.phone)
async def get_phone(message: Message, state: FSMContext):
    await state.update_data(phone=message.text)

    data = await state.get_data()
    telegram_id = message.from_user.id
    telegram_username = message.from_user.username or "не указан"

    # сохраняем все данные
    data.update({"telegram_id": telegram_id, "telegram_username": telegram_username})

    # Выводим пользователю собранную информацию

    response = await create_user(
        username=data["username"],
        password=data["password"],
        email=data["email"],
        phone=data["phone"],
        telegram_id=str(telegram_id),
        telegram_username=telegram_username,
    )

    if response == 200:
        await message.answer(
            f"✅ Регистрация завершена!\n\n"
            f"👤 Username: {data['username']}\n"
            f"📧 Email: {data['email']}\n"
            f"📱 Телефон: {data['phone']}\n"
            f"🔐 Пароль: {'*' * len(data['password'])}\n"
            f"🆔 Telegram ID: {telegram_id}\n"
            f"💬 Telegram username: @{telegram_username}"
        )

    await state.clear()
