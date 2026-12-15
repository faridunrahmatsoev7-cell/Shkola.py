import asyncio
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
PORT = int(os.getenv("PORT", 10000))

bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- СЕРВЕР БАРОИ RENDER, ТО БОТ ХОБ НАРАВАД ---
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive!")
    def log_message(self, *args):
        pass

def run_web_server():
    server = HTTPServer(("0.0.0.0", PORT), Handler)
    server.serve_forever()

threading.Thread(target=run_web_server, daemon=True).start()

# --- ҶАДВАЛИ ДАРС - дар ин ҷо ҷадвали мактаби худатро навиш ---
SCHEDULE = {
    "8А": {
        "Душанбе": ["1. Математика", "2. Информатика", "3. Забони тоҷикӣ", "4. Таърих", "5. Тарбияи ҷисмонӣ"],
        "Сешанбе": ["1. Забони русӣ", "2. Математика", "3. Физика", "4. География", "5. Мусиқӣ"],
        "Чоршанбе": ["1. Информатика", "2. Забони англисӣ", "3. Химия", "4. Биология", "5. Меҳнат"],
        "Панҷшанбе": ["1. Математика", "2. Забони тоҷикӣ", "3. Таърих", "4. Тарбияи ҷисмонӣ", "5. Расм"],
        "Ҷумъа": ["1. Физика", "2. Забони англисӣ", "3. Математика", "4. Адабиёт", "5. Информатика"],
        "Шанбе": ["1. Забони тоҷикӣ", "2. Математика", "3. География", "4. Таърих"],
    },
    "8Б": {
        "Душанбе": ["1. Забони тоҷикӣ", "2. Математика", "3. Таърих", "4. Информатика"],
        "Сешанбе": ["1. Математика", "2. Физика", "3. Забони русӣ", "4. Мусиқӣ"],
        "Чоршанбе": ["1. Информатика", "2. Химия", "3. Биология", "4. Забони англисӣ"],
        "Панҷшанбе": ["1. Забони тоҷикӣ", "2. Математика", "3. Тарбияи ҷисмонӣ", "4. Расм"],
        "Ҷумъа": ["1. Забони англисӣ", "2. Математика", "3. Адабиёт", "4. Таърих"],
        "Шанбе": ["1. Математика", "2. География", "3. Забони тоҷикӣ"],
    },
    "9А": {
        "Душанбе": ["1. Математика", "2. Информатика", "3. Физика", "4. Химия"],
        "Сешанбе": ["1. Забони тоҷикӣ", "2. Математика", "3. Таърих", "4. Забони англисӣ"],
        "Чоршанбе": ["1. Информатика", "2. Биология", "3. География", "4. Тарбияи ҷисмонӣ"],
        "Панҷшанбе": ["1. Математика", "2. Забони русӣ", "3. Адабиёт", "4. Физика"],
        "Ҷумъа": ["1. Химия", "2. Математика", "3. Забони англисӣ", "4. Таърих"],
        "Шанбе": ["1. Забони тоҷикӣ", "2. Математика", "3. Информатика"],
    },
}

HOMEWORK = {
    "8А": "Ҳоло вазифа нест.",
    "8Б": "Ҳоло вазифа нест.",
    "9А": "Ҳоло вазифа нест.",
}

user_class = {}

def classes_keyboard():
    buttons = []
    for cls in SCHEDULE.keys():
        buttons.append([InlineKeyboardButton(text=f"🏫 Синфи {cls}", callback_data=f"class:{cls}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def menu_keyboard(cls):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📅 Ҷадвали дарс", callback_data=f"jadval:{cls}")],
        [InlineKeyboardButton(text="📚 Вазифаи хонагӣ", callback_data=f"vazifa:{cls}")],
        [InlineKeyboardButton(text="🔄 Синфро иваз кун", callback_data="change")],
    ])

def days_keyboard(cls):
    buttons = []
    for day in SCHEDULE[cls].keys():
        buttons.append([InlineKeyboardButton(text=day, callback_data=f"day:{cls}:{day}")])
    buttons.append([InlineKeyboardButton(text="⬅️ Бозгашт", callback_data=f"back:{cls}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(
        "Салом! 👋\n\nМан боти мактаб ҳастам.\n\nСинфатаро интихоб кун:",
        reply_markup=classes_keyboard()
    )

@dp.callback_query(F.data.startswith("class:"))
async def choose_class(callback: types.CallbackQuery):
    cls = callback.data.split("class:", 1)[1]
    user_class[callback.from_user.id] = cls
    await callback.message.answer(f"Синфи ту: {cls} ✅\n\nЧӣ нишон диҳам?", reply_markup=menu_keyboard(cls))
    await callback.answer()

@dp.callback_query(F.data.startswith("jadval:"))
async def show_days(callback: types.CallbackQuery):
    cls = callback.data.split("jadval:", 1)[1]
    await callback.message.answer(f"📅 Ҷадвали синфи {cls}:\n\nРӯзро интихоб кун:", reply_markup=days_keyboard(cls))
    await callback.answer()

@dp.callback_query(F.data.startswith("day:"))
async def show_schedule(callback: types.CallbackQuery):
    _, cls, day = callback.data.split(":", 2)
    lessons = "\n".join(SCHEDULE[cls][day])
    await callback.message.answer(
        f"📅 Синфи {cls} — {day}:\n\n{lessons}",
        reply_markup=menu_keyboard(cls)
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("vazifa:"))
async def show_homework(callback: types.CallbackQuery):
    cls = callback.data.split("vazifa:", 1)[1]
    await callback.message.answer(
        f"📚 Вазифаи хонагӣ — Синфи {cls}:\n\n{HOMEWORK.get(cls, 'Ҳоло вазифа нест.')}",
        reply_markup=menu_keyboard(cls)
    )
    await callback.answer()

@dp.callback_query(F.data == "change")
async def change_class(callback: types.CallbackQuery):
    await callback.message.answer("Синфатаро аз нав интихоб кун:", reply_markup=classes_keyboard())
    await callback.answer()

@dp.callback_query(F.data.startswith("back:"))
async def back_menu(callback: types.CallbackQuery):
    cls = callback.data.split("back:", 1)[1]
    await callback.message.answer("Чӣ нишон диҳам?", reply_markup=menu_keyboard(cls))
    await callback.answer()

@dp.message(Command("add"))
async def add_homework(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("Ту админ нестӣ 😅")
        return
    try:
        parts = message.text.split(" ", 2)
        cls = parts[1]
        text = parts[2]
        HOMEWORK[cls] = text
        await message.answer(f"✅ Вазифа барои синфи {cls} илова шуд:\n\n{text}")
    except:
        await message.answer("Нодуруст навиштӣ.\n\nНамуна:\n/add 8А Математика саҳ 45 масъала 12-15")

async def main():
    print("Боти мактаб кор мекунад! ✅")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
