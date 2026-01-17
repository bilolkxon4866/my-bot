import asyncio
from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.filters import Command
from aiogram import Router, F
import mysql.connector

API_TOKEN = "8243879631:AAHi8L09sfNzt4FdKBxbiV5Ddq8eJFXMnco"

# MySQL ga ulanish
db = mysql.connector.connect(
    host="localhost",
    user="mybotuser",        # MySQL foydalanuvchi nomi
    password="1234",  # MySQL paroli
    database="mybotdb"       # MySQL bazasi
)
cursor = db.cursor()

# Jadval yaratish
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    chat_id BIGINT UNIQUE,
    first_name VARCHAR(255),
    last_name VARCHAR(255),
    username VARCHAR(255)
)
""")

def add_user(message: Message):
    cursor.execute("""
        INSERT IGNORE INTO users (chat_id, first_name, last_name, username)
        VALUES (%s, %s, %s, %s)
    """, (message.from_user.id, message.from_user.first_name,
          message.from_user.last_name, message.from_user.username))
    db.commit()

router = Router()

# /start buyrug'iga javob
@router.message(Command("start"))
async def start_handler(message: Message):
    add_user(message)  # foydalanuvchini bazaga qo‘shish
    await message.answer("Salom! Men suhbatlashadigan botman 🤖\nMenga gap yozing yoki YouTube/Instagram link tashlang.")

# /users buyrug'i - foydalanuvchilar sonini ko‘rsatadi
@router.message(Command("users"))
async def users_handler(message: Message):
    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]
    await message.answer(f"📊 Hozircha {count} ta foydalanuvchi botdan foydalangan.")

# Oddiy suhbat handler
@router.message(F.text)
async def chat_handler(message: Message):
    add_user(message)  # foydalanuvchini bazaga qo‘shish
    text = message.text.lower()

    if "salom" in text:
        await message.answer("Salom! Qalaysiz?")
    elif "qalaysiz" in text or "qalesiz" in text:
        await message.answer("Yaxshi, rahmat! O'zingiz qalaysiz?")
    elif "nima gap" in text:
        await message.answer("Tinchlik, o'zingizda nima gap?")
    elif "yaxshi" in text:
        await message.answer("Zo'r! Men ham yaxshi ishlayapman 🤖")
    elif "rahmat" in text:
        await message.answer("Arzimaydi! 🙂 Siz ham yaxshi bo'ling.")
    elif "o'zingizdachi" in text or "sizdachi" in text:
        await message.answer("Men ham yaxshi ishlayapman, rahmat!")
    elif "youtube.com" in text or "youtu.be" in text:
        await message.answer("🎬 Bu YouTube linki ekan. Men sizga video haqida ma’lumot topib bera olaman.")
    elif "instagram.com" in text:
        await message.answer("📸 Bu Instagram linki ekan. Men sizga post haqida ma’lumot topib bera olaman.")
    else:
        await message.answer("Qiziq savol! 🙂 Lekin men hali hammasiga javob bera olmayman.")

async def main():
    bot = Bot(API_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
