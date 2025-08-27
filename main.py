import asyncio
import logging
import sys
from os import getenv

from aiogram import Bot, Dispatcher, html
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from dotenv import load_dotenv

load_dotenv()
TOKEN = getenv("BOT_TOKEN")

dp = Dispatcher()

# Faqat bitta knopka — Manzil
manzil_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Manzil")],
    ],
    resize_keyboard=True
)

# Inline manzil variantlari
manzil_inline_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🏭 G‘isht zavodi", callback_data="manzil_1")],
        [InlineKeyboardButton(text="🪣 Tsement zavodi", callback_data="manzil_2")],
        [InlineKeyboardButton(text="🏖 Qum zavodi", callback_data="manzil_3")]
    ]
)

class WallCalc(StatesGroup):
    waiting_for_length = State()
    waiting_for_height = State()


@dp.message(CommandStart())
async def command_start_handler(message: Message, state: FSMContext) -> None:
    await message.answer(
        f"👋 Assalomu alaykum {html.bold(message.from_user.full_name)}!\n"
        "Bu — Narx hisoblovchi kalkulyator bot."
    )
    await message.answer(
        "📐 Bu bot yordamida siz devor qurish yoki boshqa ishlar uchun "
        "kerakli materiallar miqdorini va taxminiy narxni tez hisoblab olasiz."
    )
    await message.answer(
        "🧱 Masalan:\n"
        "— Devor qurish uchun materiallar\n"
        "— Ta’mirlash ishlari narxi\n"
        "— Xona bo‘yicha smeta"
    )
    await message.answer(
        "✅ Shunchaki kerakli o‘lchamlarni kiriting — biz sizga hisob-kitobni chiqarib beramiz!"
    )
    await message.answer(
        "📌 Keling, boshlaymiz.\n"
        "Devor uzunligini metrda kiriting (masalan: 4):"
    )
    await state.set_state(WallCalc.waiting_for_length)

# 1-qadam: devor uzunligini qabul qilish
@dp.message(WallCalc.waiting_for_length)
async def process_length(message: Message, state: FSMContext):
    try:
        length = float(message.text.replace(",", "."))
        await state.update_data(length=length)
        await message.answer("📐 Endi devor balandligini kiriting. Masalan: 2.5")
        await state.set_state(WallCalc.waiting_for_height)
    except ValueError:
        await message.answer("❌ Iltimos, uzunlikni to'g'ri kiriting. Masalan: 4 yoki 4.5")

# 2-qadam: devor balandligini qabul qilish va hisoblash
@dp.message(WallCalc.waiting_for_height)
async def process_height(message: Message, state: FSMContext):
    try:
        height = float(message.text.replace(",", "."))
        data = await state.get_data()
        length = data["length"]

        # Hisoblash formulasi
        area = length * height
        bricks = area * 50
        cement = area * 0.03
        sand = area * 0.05
        price = int(bricks * 1000 + cement * 800000 + sand * 500000)

        await message.answer(
            f"✅ Natija:\n\n"
            f"📐 Devor yuzasi: {area:.2f} m²\n"
            f"🧱 G‘isht: {int(bricks)} dona\n"
            f"🪣 Tsement: {cement:.2f} m³\n"
            f"🏖 Qum: {sand:.2f} m³\n"
            f"💰 Shu mahsulotlar shu narhga togri kelyapti: {price:,} so‘m\n\n"
            f"va qo‘shimchasiga joylashuvni olish uchun Manzil tugmasini bosing",
            reply_markup=manzil_kb
        )

        await state.clear()
    except ValueError:
        await message.answer("❌ Iltimos, balandlikni to'g'ri kiriting. Masalan: 2.5")

# Manzil tugmasi bosilganda inline 3 ta variant chiqadi
@dp.message(lambda message: message.text.lower() == "manzil")
async def manzil_options(message: Message):
    await message.answer("📍 Qaysi manzilni ko‘rsatamiz?", reply_markup=manzil_inline_kb)

# Inline tugma bosilganda javob qaytarish
@dp.callback_query(lambda call: call.data.startswith("manzil_"))
async def send_location(call: CallbackQuery):
    locations = {
        "manzil_1": (41.330000, 69.330000, "🏭 Bu g‘isht zavodi joylashuvi"),
        "manzil_2": (41.315000, 69.279000, "🪣 Bu tsement zavodi joylashuvi"),
        "manzil_3": (41.340000, 69.350000, "🏖 Bu qum zavodi joylashuvi"),
    }

    lat, lon, text = locations[call.data]
    await call.message.answer_location(latitude=lat, longitude=lon)
    await call.message.answer(text)
    await call.answer()  # loading belgisi yo‘qolishi uchun

async def main() -> None:
    bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await dp.start_polling(bot)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())
