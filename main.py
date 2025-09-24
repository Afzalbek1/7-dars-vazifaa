import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import CommandStart, Command
import json
from environs import Env


env = Env()
env.read_env()
TOKEN = env.str("TOKEN")


dp = Dispatcher()

user_data={}

def save_to_json():
    with open("users.json", "w",) as f:
        json.dump(user_data, f, ensure_ascii=False, indent=4)

@dp.message(CommandStart())
async def start(message: Message):
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🇺🇿 O'zbekcha"),
             KeyboardButton(text="🇷🇺 Русский"),
             KeyboardButton(text="🇬🇧 English")]
        ],
        resize_keyboard=True
    )
    await message.answer("Iltimos, tilni tanlang:", reply_markup=keyboard)

@dp.message(F.text.in_(["🇺🇿 O'zbekcha", "🇷🇺 Русский", "🇬🇧 English"]))
async def ask_name(message: Message):
    user_data[message.from_user.id] = {"lang": message.text}
    await message.answer("Ism va familiyangizni kiriting:", reply_markup=types.ReplyKeyboardRemove())

@dp.message()
async def ask_phone(message: Message):
    uid = message.from_user.id
    if uid in user_data and "name" not in user_data[uid]:
        user_data[uid]["name"] = message.text
        keyboard = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="📱 Telefon raqamni yuborish", request_contact=True)]],
            resize_keyboard=True
        )
        await message.answer("Telefon raqamingizni yuboring:", reply_markup=keyboard)


@dp.message(F.contact)
async def ask_location(message: Message):
    uid = message.from_user.id
    user_data[uid]["phone"] = message.contact.phone_number
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📍 Lokatsiyani yuborish", request_location=True)]],
        resize_keyboard=True
    )
    await message.answer("Joylashuvingizni yuboring:", reply_markup=keyboard)

@dp.message(F.location)
async def registration_done(message: Message):
    uid = message.from_user.id
    user_data[uid]["location"] = f"{message.location.latitude}, {message.location.longitude}"

    save_to_json()

    await message.answer(
        "🎉 Siz ro‘yxatdan muvaffaqiyatli o'tdingiz!\n\n"
        f"👤 Ism Familiya: {user_data[uid]['name']}\n"
        f"📱 Telefon: {user_data[uid]['phone']}\n"
        f"🌍 Joylashuv: {user_data[uid]['location']}",
        reply_markup=types.ReplyKeyboardRemove()
    )

@dp.message(Command("help"))
async def bot_help(message: Message):
    await message.answer(" Bu bot kitob do‘koni uchun mo‘ljallangan.\n/start orqali ro‘yxatdan o‘ting.")

@dp.message(Command("about"))
async def bot_about(message: Message):
    await message.answer("📚 Kitob do‘koni bot.\nBy Afzalbek")


async def main():
    bot = Bot(token=TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
