from aiogram import Bot, types
from dotenv import load_dotenv
import os

load_dotenv()

TOKEN = os.environ["TELEGRAM_TOKEN"]
API = os.environ["API"]

bot = Bot(token=TOKEN)