from aiogram.fsm.state import State, StatesGroup


class User(StatesGroup):
    username: str = State()
    password: str = State()
    email: str = State()
    phone: str = State()
    telegram_id: str = State()
    telegram_username: str = State()
