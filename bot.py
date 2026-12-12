import asyncio
import io
import json
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (BufferedInputFile, KeyboardButton, Message,
                           ReplyKeyboardMarkup, WebAppInfo)
from openpyxl import Workbook

TOKEN = "ВСТАВЬ_ТОКЕН_ОТ_BOTFATHER"
WEBAPP_URL = "https://ТВОЙ_НИК.github.io/fintracker/"   # ссылка на index.html (GitHub Pages)

dp = Dispatcher()


def main_keyboard() -> ReplyKeyboardMarkup:
    # Кнопка с web_app открывает Mini App внутри Telegram.
    # Именно такая кнопка (не inline) позволяет странице вернуть данные боту через sendData.
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Открыть ФинТрекер", web_app=WebAppInfo(url=WEBAPP_URL))]],
        resize_keyboard=True,
    )


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет, я твой личный помощник в финансах — ФинТрекер",
        reply_markup=main_keyboard(),
    )


@dp.message(F.web_app_data)
async def from_mini_app(message: Message):
    # Сюда приходит текст, который Mini App отправила через Telegram.WebApp.sendData(...)
    data = json.loads(message.web_app_data.data)

    if data.get("action") == "export_table":
        wb = Workbook()
        ws = wb.active
        ws.title = "Таблица"
        ws.append(data["cols"])          # первая строка — заголовки
        for row in data["rows"]:
            ws.append(row)               # остальные строки — данные

        buf = io.BytesIO()
        wb.save(buf)

        name = "".join(c for c in data["name"] if c not in '\\/:*?"<>|') or "table"
        await message.answer_document(
            BufferedInputFile(buf.getvalue(), filename=f"{name}.xlsx"),
            caption="Твоя таблица в Excel",
        )


async def main():
    logging.basicConfig(level=logging.INFO)
    bot = Bot(TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
