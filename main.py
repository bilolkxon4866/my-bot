import asyncio
import aiohttp
import mysql.connector

from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import Message
from aiogram.filters import Command

BOT_TOKEN = "8243879631:AAHi8L09sfNzt4FdKBxbiV5Ddq8eJFXMnco"
API_TOKEN = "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"

# ================== MYSQL ==================
db = mysql.connector.connect(
    host="localhost",
    user="mybotuser",
    password="1234",
    database="mybotdb"
)

cursor = db.cursor()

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
    """, (
        message.from_user.id,
        message.from_user.first_name,
        message.from_user.last_name,
        message.from_user.username
    ))
    db.commit()

# ================== AI ==================
async def ask_ai(question):
    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "arcee-ai/trinity-large-preview:free",
        "messages": [
            {
                "role": "system",
                "content": "Siz o'zbek tilida javob beradigan yordamchi botsiz. Har doim o'zbek tilida, qisqa va lo'nda javob bering. Oddiy savollarga 1-2 jumlada javob bering. Keraksiz izoh va tushuntirish bermang."            },
            {
                "role": "user",
                "content": question
            }
        ]
    }

    async with aiohttp.ClientSession() as session:
        async with session.post(url, headers=headers, json=data) as response:
            result = await response.json()

            try:
                content = result["choices"][0]["message"]["content"]
                if content is None or content.strip() == "":
                    return "❌ Model bo'sh javob qaytardi, boshqa savol bering"
                return content
            except:
                return "❌ AI javob bermadi"
# ================== ROUTER ==================
router = Router()

# /start
@router.message(Command("start"))
async def start_handler(message: Message):
    add_user(message)
    await message.answer(
        "Salom! Men AI botman 🤖\n"
        "Menga istalgan savol yozing."
    )

# /users
@router.message(Command("users"))
async def users_handler(message: Message):
    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]

    await message.answer(f"📊 Botdan {count} ta foydalanuvchi foydalangan.")

# CHAT
@router.message(F.text)
async def chat_handler(message: Message):
    add_user(message)

    text = message.text.lower()

    if "salom" in text:
        await message.answer("Salom! Qalaysiz?")
    elif "rahmat" in text:
        await message.answer("Arzimaydi 🙂")
    else:
        await message.answer("⏳ O‘ylayapman...")

        ai_javob = await ask_ai(message.text)

        await message.answer(ai_javob)

# ================== MAIN ==================
async def main():
    bot = Bot('8243879631:AAHi8L09sfNzt4FdKBxbiV5Ddq8eJFXMnco')
    dp = Dispatcher()

    dp.include_router(router)

    print("✅ Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
