from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.client.default import DefaultBotProperties
from aiogram.types import FSInputFile
from aiogram.client.session.aiohttp import AiohttpSession

import asyncio
import logging
from gtts import gTTS
from inline import lang_btn, admin_panel
from translate import tarjimon
import os

logging.basicConfig(level=logging.INFO)

PROXY_URL = "http://proxy.server:3128"
session = AiohttpSession(proxy=PROXY_URL)
TOKEN = "8348929162:AAFYEeKdM-6yW5QU9mn1zjNM02V6fkCBoz0"

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode="HTML"), session=session)

dp = Dispatcher()

ADMIN = [226876455]

admin_state = {}


@dp.message(CommandStart())
async def start_hendler(message: types.Message):
    user_id = message.from_user.id
    full_name = message.from_user.full_name

    if user_id in ADMIN:
        await message.answer(
            "👑 <b>Salom Admin!</b>\n\n"
            "Nima o‘zgartirmoqchisiz?",
            reply_markup=admin_panel
        )
    else:
        await message.answer(
            f"👋 <b>Salom {full_name}!</b>\n\n"
            "🤖 Botga xush kelibsiz.\n"
            "✍️ Tarjima qilmoqchi bo‘lgan matningizni kiriting"
        )


user_data = {}


@dp.message(F.text)
async def get_text(message: types.Message):
    user_id = message.from_user.id
    text = message.text

    # 👑 ADMIN HOLATI BOR BO‘LSA — TARJIMA QILMAYMIZ
    if user_id in ADMIN and user_id in admin_state:

        if admin_state[user_id] == "add_lang_name":
            admin_state[user_id] = "add_lang_code"
            admin_state[f"{user_id}_lang_name"] = text

            await message.answer(
                "✅ Yaxshi.\n"
                "Endi til kodini yuboring.\n"
                "Masalan: <code>ko</code>"
            )
            return

        if admin_state[user_id] == "add_lang_code":
            lang_name = admin_state.get(f"{user_id}_lang_name")
            lang_code = text.lower()

            # 🔥 HOZIRCHA FAKE (keyin saqlaymiz)
            await message.answer(
                f"✅ Til qo‘shildi:\n\n"
                f"🌐 Nomi: <b>{lang_name}</b>\n"
                f"🔤 Kodi: <code>{lang_code}</code>"
            )

            # holatni tozalaymiz
            admin_state.pop(user_id)
            admin_state.pop(f"{user_id}_lang_name")
            return

    # 👤 ODDIY USER UCHUN
    user_data[user_id] = text
    await message.answer(
        "Qaysi tilga tarjima qilmoqchisiz?",
        reply_markup=lang_btn
    )




@dp.callback_query(F.data.startswith("admin_"))
async def admin_actions(callback: types.CallbackQuery):
    await callback.answer()

    if callback.from_user.id not in ADMIN:
        await callback.message.answer("⛔ Siz admin emassiz")
        return

    if callback.data == "admin_add_lang":
        admin_state[callback.from_user.id] = "add_lang_name"
        await callback.message.answer(
            "➕ <b>Til qo‘shish</b>\n\n"
            "Til nomini yuboring.\n"
            "Masalan: <code>Koreys</code>"
        )

    elif callback.data == "admin_delete_lang":
        admin_state[callback.from_user.id] = "delete_lang"
        await callback.message.answer(
            "❌ <b>Tilni yo‘q qilish</b>\n\n"
            "O‘chirmoqchi bo‘lgan til nomini yuboring.\n"
            "Masalan: <code>Fra</code>"
        )



@dp.callback_query()
async def get_user_lang(callback: types.CallbackQuery):
    await callback.answer()

    user_id = callback.from_user.id
    user_lang = callback.data
    user_text = user_data.get(user_id)

    if not user_text:
        await callback.message.answer("❗ Avval matn yuboring")
        return

    tarjima_matn = await tarjimon(user_text, user_lang)

    file_name = f"voice_{user_id}.mp3"

    try:
        tts = gTTS(text=tarjima_matn, lang=user_lang)
        tts.save(file_name)

        voice = FSInputFile(file_name)
        await callback.message.answer_voice(
            voice=voice,
            caption=tarjima_matn
        )
    except:
        await callback.message.answer(
            f"❌ Bu til ovozga o‘girilmaydi.\n\n📄 Tarjima:\n{tarjima_matn}"
        )
    finally:
        if os.path.exists(file_name):
            os.remove(file_name)


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
