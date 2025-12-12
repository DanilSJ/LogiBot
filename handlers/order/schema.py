from aiogram.fsm.state import State, StatesGroup


class Order(StatesGroup):
    name: str = State()
    address = State()
