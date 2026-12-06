
import asyncio
import random
import os

from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    CallbackQuery
)
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.keyboard import InlineKeyboardBuilder


# Загрузка настроек
load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("Не найден BOT_TOKEN в файле .env")


# Создание бота и диспетчера
bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())


# Состояние для задания №3
class NumberStates(StatesGroup):
    waiting_for_count = State()


# ЗАДАНИЕ 1
# Кнопки приветствия

greeting_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="Привет"),
            KeyboardButton(text="Пока")
        ],
        [
            KeyboardButton(text="Как дела?")
        ]
    ],
    resize_keyboard=True
)


@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        "Выберите действие",
        reply_markup=greeting_keyboard
    )


@dp.message(F.text == "Привет")
async def hello_handler(message: Message):
    await message.answer("Привет! Рад тебя видеть!")


@dp.message(F.text == "Пока")
async def goodbye_handler(message: Message):
    await message.answer("Пока! До встречи!")


@dp.message(F.text == "Как дела?")
async def mood_handler(message: Message):
    await message.answer("У меня всё отлично! А у тебя?")


# ЗАДАНИЕ 2
# Кнопки цветов

color_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="Красный"),
            KeyboardButton(text="Зелёный"),
            KeyboardButton(text="Синий")
        ]
    ],
    resize_keyboard=True
)


@dp.message(Command("colors"))
async def colors_handler(message: Message):
    await message.answer(
        "Выберите цвет:",
        reply_markup=color_keyboard
    )


@dp.message(F.text.in_(["Красный", "Зелёный", "Синий"]))
async def color_choice_handler(message: Message):
    await message.answer(
        f"Вы выбрали цвет: {message.text}"
    )


# ЗАДАНИЕ 3
# Генерация случайных чисел

@dp.message(Command("numbers"))
async def numbers_handler(message: Message, state: FSMContext):
    await state.set_state(NumberStates.waiting_for_count)

    await message.answer(
        "Введите количество кнопок (от 1 до 20):"
    )


@dp.message(NumberStates.waiting_for_count)
async def count_handler(message: Message, state: FSMContext):

    if not message.text or not message.text.isdigit():
        await message.answer("Пожалуйста, введите целое число.")
        return

    count = int(message.text)

    if count < 1 or count > 20:
        await message.answer(
            "Введите число от 1 до 20."
        )
        return

    await state.clear()

    numbers = random.sample(range(1, 101), count)

    builder = InlineKeyboardBuilder()

    for number in numbers:
        builder.button(
            text=str(number),
            callback_data=f"number:{number}"
        )

    builder.adjust(3)

    await message.answer(
        "Выберите число:",
        reply_markup=builder.as_markup()
    )


@dp.callback_query(F.data.startswith("number:"))
async def number_callback(callback: CallbackQuery):

    number = callback.data.split(":")[1]

    await callback.answer()

    await callback.message.answer(
        f"Вы выбрали число {number}"
    )


# Запуск бота

async def main():
    print("Бот успешно запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
