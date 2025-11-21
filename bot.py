```python
# bot.py
# Asosiy Telegram bot — aiogram (v2) ishlatilgan
# Flask ilovasini (uptime endpoint) alohida threadda ishga tushiramiz
# Har bir qadam kodi ichida izohlar (O'zbek tilida) mavjud.

import os
import asyncio
import logging
import threading
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, executor, types
from modules.pdf_handler import extract_text_from_pdf, save_text_as_pdf
from modules.translator import Translator
from modules.files import cleanup_files
from pathlib import Path

# Flask app yaratish modulini import qilamiz (create_app funksiyasi)
from flask_app import create_app

# Yozuvlarni yoqish
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# .env yuklash
load_dotenv()
TELEGRAM_TOKEN = os.getenv("8537929278:AAFQm8duqu6OzG_DmJAFIbEgxqrP_qRq4Os")
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 10 * 1024 * 1024))  # default 10 MB
FONT_PATH = os.getenv("FONT_PATH", "fonts/DejaVuSans.ttf")
TRANSLATOR_PROVIDER = os.getenv("TRANSLATOR_PROVIDER", "openai")

if not TELEGRAM_TOKEN:
    logger.error("TELEGRAM_TOKEN .env faylida aniqlanmagan.")
    raise SystemExit("Iltimos .env faylini to'ldiring")

bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher(bot)

# Translator obyekti (OpenAI yoki Google)
translator = Translator(provider=TRANSLATOR_PROVIDER)

# Simple in-memory user language selection (soddalashgan)
USER_LANG = {}  # user_id -> source_language_code (en, ru, tr, de)

# Inline tugmalar (til tanlash) yaratish funksiyasi
def get_language_keyboard():
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("Inglizcha -> O'zbekcha", callback_data="lang_en"),
        types.InlineKeyboardButton("Ruscha -> O'zbekcha", callback_data="lang_ru"),
        types.InlineKeyboardButton("Turkcha -> O'zbekcha", callback_data="lang_tr"),
        types.InlineKeyboardButton("Nemischa -> O'zbekcha", callback_data="lang_de"),
    )
    return kb

@dp.message_handler(commands=['start', 'help'])
async def cmd_start(message: types.Message):
    """
    /start - foydalanuvchini kutib olish va til tanlashni taklif qilish
    """
    await message.reply(
        "Salom! Men PDF tarjima botiman.\n"
        "Iltimos tarjima qilinadigan PDF faylni yuborishdan oldin manba tilini tanlang.",
        reply_markup=get_language_keyboard()
    )

@dp.callback_query_handler(lambda c: c.data and c.data.startswith('lang_'))
async def process_language_selection(callback_query: types.CallbackQuery):
    """
    Inline tugma orqali tanlangan tilni USER_LANG ga saqlaymiz.
    """
    user_id = callback_query.from_user.id
    data = callback_query.data  # e.g., lang_en
    lang = data.split('_', 1)[1]
    USER_LANG[user_id] = lang
    await bot.answer_callback_query(callback_query.id, text=f"Manba tili {lang} deb o'rnatildi.")
    await bot.send_message(user_id, f"Til muvaffaqiyatli o'rnatildi: {lang}\nEndi PDF yuboring (maks 10 MB).")

@dp.message_handler(content_types=[types.ContentType.DOCUMENT])
async def handle_document(message: types.Message):
    """
    PDF faylni qabul qilish va butun jarayonni bajarish:
    - Hajmni tekshirish
    - Saqlash
    - Matnni chiqarish (PDF yoki OCR)
    - Tarjima qilish
    - Tarjima qilingan matnni .txt va .pdf ga yozish
    - Foydalanuvchiga jo'natish
    """
    user_id = message.from_user.id

    # Foydalanuvchi oldin til tanlaganini tekshiramiz
    src_lang = USER_LANG.get(user_id)
    if not src_lang:
        await message.reply("Iltimos avval manba tilini tanlang (masalan /start va tugmalardan foydalaning).")
        return

    doc = message.document
    if not doc.mime_type == "application/pdf":
        await message.reply("Iltimos PDF fayl yuboring.")
        return

    # Fayl hajmi cheklovi
    if doc.file_size > MAX_FILE_SIZE:
        await message.reply("Kechirasiz, fayl hajmi 10 MB dan oshmasligi kerak.")
        return

    await message.reply("Fayl qabul qilindi. Yuklanmoqda va ishlanmoqda... Iltimos kuting.")
    # Faylni vaqtinchalik saqlash
    tmp_dir = Path("tmp")
    tmp_dir.mkdir(exist_ok=True)
    temp_pdf_path = tmp_dir / f"{user_id}_{doc.file_id}.pdf"
    await message.document.download(destination_file=str(temp_pdf_path))

    # Matnni olish (PyMuPDF yoki OCR)
    try:
        await message.reply("PDF dan matn olinmoqda...")
        loop = asyncio.get_event_loop()
        # extract_text_from_pdf CPU-bound bo'lishi mumkin, shuning uchun executor orqali chaqirish yaxshi.
        extracted_text = await loop.run_in_executor(None, extract_text_from_pdf, str(temp_pdf_path))

        # Agar ekstraktsiya juda qisqa bo'lsa, OCR ishlatilgan yoki noto'g'ri bo'lishi mumkin
        if not extracted_text or len(extracted_text.strip()) < 20:
            await message.reply("Sahifalar skanerlangan ko'rinadi yoki matn kam — OCR orqali qayta urinish...")
            # extract_text_from_pdf funksiyasi ichida OCR ham amalga oshiriladi, lekin agar siz alohida funk kerak deb bilsangiz o'zgartiring.

        await message.reply("Matn muvaffaqiyatli olindi. Tarjima qilinmoqda...")

        # Tarjima qilish (sync bo'lsa executor orqali)
        translated_text = await loop.run_in_executor(
            None,
            lambda: translator.translate(extracted_text, src_lang=src_lang, target_lang="uz")
        )

        await message.reply("Tarjima tugadi. Fayllar tayyorlanmoqda...")

        # Saqlash uchun vaqtinchalik fayl nomlari
        translated_txt_path = tmp_dir / f"{user_id}_{doc.file_id}_translated.txt"
        translated_pdf_path = tmp_dir / f"{user_id}_{doc.file_id}_translated.pdf"

        # Matn faylini yozish (UTF-8)
        translated_txt_path.write_text(translated_text, encoding="utf-8")

        # PDF yaratish (FPDF2) — uni sync qilib executor orqali bajarish
        await loop.run_in_executor(None, save_text_as_pdf, translated_text, str(translated_pdf_path), FONT_PATH)

        # Foydalanuvchiga yuborish
        await bot.send_document(user_id, types.InputFile(path_or_bytesio=str(translated_pdf_path)))
        await bot.send_document(user_id, types.InputFile(path_or_bytesio=str(translated_txt_path)))
        await message.reply("Tarjima qilingan fayllar yuborildi. Yana PDF yuborish uchun tilni yangilang yoki xabar yuboring.")
    except Exception as e:
        logger.exception("Xato yuz berdi:")
        await message.reply(f"Kechirasiz, xatolik yuz berdi: {e}")
    finally:
        # Tashqi vaqtinchalik fayllarni tozalash (faqat user_id prefiksi bilan)
        await cleanup_files(tmp_dir, prefix=str(user_id))

def run_flask_thread():
    """
    Flask ilovasini alohida threadda ishga tushirish.
    UptimeRobot uchun /health yoki /uptime endpointlarini taqdim etadi.
    """
    app = create_app()
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8080"))
    # use_reloader=False muhim: reloader tarmoqli ikkilanishga olib kelmasligi uchun
    app.run(host=host, port=port, debug=False, use_reloader=False)

if __name__ == '__main__':
    # Flask serverni fon threadda ishga tushiramiz (monitoring uchun)
    flask_thread = threading.Thread(target=run_flask_thread, daemon=True)
    flask_thread.start()
    logger.info("Flask (health endpoint) fon threadda ishga tushirildi.")

    # Aiogram polling (Telegram bot) — bu yerda asosiy jarayon bloklanadi
    executor.start_polling(dp, skip_updates=True)