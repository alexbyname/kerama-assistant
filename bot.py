from aiogram.types import BotCommand
import asyncio
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from tile_calc import calculate_order, find_tile
from validators import parse_positive_float, NonPositiveNumberError
import chromadb
from openai import OpenAI
from chromadb.utils import embedding_functions
import logging
from database import init_db, save_calculation, get_user_calculations

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler("bot.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

ru_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="paraphrase-multilingual-MiniLM-L12-v2"
)

chroma_client = chromadb.PersistentClient(path="./chroma_db")
load_dotenv()

    # Подключаемся к OpenRouter через стандартный клиент OpenAI
llm_client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

collection = chroma_client.get_or_create_collection(
    name="kerama_sanitary_ru",
    embedding_function=ru_ef
)

# Загружаем токен из .env
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Создаём объект бота и диспетчера (маршрутизатора сообщений)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Реакция на команду /start
@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer("Привет! Я консультант Kerama Marazzi. Напишите, какую сантехнику вы ищете, или нажмите /calc для расчёта плитки")

# Объявляем шаги анкеты калькулятора
class CalcForm(StatesGroup):
    waiting_for_article = State()
    waiting_for_area = State()

# Шаг 0: Пользователь нажал /calc
@dp.message(Command("calc"))
async def cmd_calc(message: types.Message, state: FSMContext):
    await state.set_state(CalcForm.waiting_for_article)
    await message.answer("Введите артикул плитки (например, SG150000N):")

@dp.message(Command("cancel"))
async def cmd_cancel(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Действие отменено. Чем я могу помочь?")

@dp.message(Command("history"))
async def cmd_history(message: types.Message):
    rows = get_user_calculations(message.from_user.id)
    if not rows:
        await message.answer("У вас пока нет сохранённых расчётов")
        return
    lines = ["📋 Ваши последние расчёты:"]
    for row in rows:
        price_str = f" — {row[6]} руб." if row[6] else ""
        lines.append(f"• {row[3]} | {row[4]} м² → {row[5]} кор.{price_str} ({row[7]})")

    await message.answer("\n".join(lines))

# Шаг 1: Принимаем артикул и ищем плитку в каталоге
@dp.message(CalcForm.waiting_for_article)
async def process_article(message: types.Message, state: FSMContext):
    if not message.text:
        await message.answer("Пожалуйста, отправьте текстовое сообщение.")
        return
    
    tile = find_tile(message.text)
    if not tile:
        await message.answer("Артикул не найден. Проверьте написание и введите ещё раз (или /cancel для отмены):")
        return

    await state.update_data(tile=tile)
    await state.set_state(CalcForm.waiting_for_area)
    await message.answer(
        f"Найдена плитка: {tile['title']} (в коробке {tile['box_area']} м²).\n"
        f"Теперь введите площадь поверхности в м²:"
    )

# Шаг 2: Принимаем площадь и считаем заказ
@dp.message(CalcForm.waiting_for_area)
async def process_area(message: types.Message, state: FSMContext):
    if not message.text:
        await message.answer("Пожалуйста, отправьте текстовое сообщение.")
        return

    try:
        area = parse_positive_float(message.text)
    except NonPositiveNumberError:
        await message.answer("Ошибка: число должно быть больше нуля (например, 5 или 2.5). Попробуйте ещё раз:")
        return
               
    except ValueError:
        await message.answer("Ошибка: нужно ввести число (например, 5 или 2.5). Попробуйте ещё раз:")
        return
        
    data = await state.get_data()
    tile = data["tile"]
    order = calculate_order(area=area, box_area=tile["box_area"], price_per_sqm=tile.get("price_per_sqm"))
    save_calculation(
        message.from_user.id,
        message.from_user.full_name, 
        tile["article"],
        area,  
        order["boxes"],
        order["total_price"]
    )

    price_line = f"\n• Итоговая стоимость: {order['total_price']} руб." if order.get("total_price") else ""
    await message.answer(
        f"📐 Расчёт для {tile['title']}:\n"
        f"• Площадь с запасом 10%: {order['total_area']} м²\n"
        f"• Нужно коробок: {order['boxes']} шт. (всего {order['bought_area']} м²)"
        f"{price_line}"
    )
    await state.clear()


ALLOWED_CATEGORIES = ["Раковины", "Унитазы", "Биде", "Комплектующие"]

def detect_category(user_text: str) -> str | None:
    response = llm_client.chat.completions.create(
        model="openrouter/free",
        messages=[
            {
                "role": "system",
                "content": (
                    "Ты классификатор запросов. Определи категорию товара из списка: "
                    "Раковины, Унитазы, Биде, Комплектующие. "
                    "Ответь СТРОГО одним словом из этого списка. "
                    "Если категория не ясна или их несколько — ответь ALL."
                )
            },
            {"role": "user", "content": user_text}
        ]
    )
    category = response.choices[0].message.content.strip()
    return category if category in ALLOWED_CATEGORIES else None

# Реакция на любое обычное текстовое сообщение
@dp.message()
async def handle_text(message: types.Message):

        if not message.text:
            await message.answer("Пожалуйста, отправьте текстовое сообщение.")
            return
       
        user_text = message.text
        
        await bot.send_chat_action(chat_id=message.chat.id, action="typing")

               
        try:
            category = detect_category(user_text)
            where_filter = {"category": category} if category else None
            logging.info(f"Запрос: '{user_text}' | Фильтр категории: {where_filter}")
            
            results = collection.query(
                    query_texts=[user_text],
                    n_results=3,
                    where=where_filter
                )

            found_docs = results["documents"][0]

            context = "\n\n---\n\n".join(found_docs)


            # Делаем первый запрос к бесплатной модели
            response = llm_client.chat.completions.create(
                model="openrouter/free",
                messages=[
                    {
                    "role": "system", 
                    "content": (
                            "Ты вежливый и экспертный консультант Kerama Marazzi. "
                            "Отвечай клиенту, опираясь ТОЛЬКО на карточки товаров ниже. "
                            "Указывай точные артикулы, размеры и ссылки на товары. "
                            "Если в списке нет подходящего товара — честно скажи об этом."
                        )
                    },
                    {
                        "role": "user",
                        "content": f"Каталог товаров:\n{context}\n\nВопрос клиента: {user_text}"
                    }
                ]
            )

            answer_text = response.choices[0].message.content   

            selected_meta = results["metadatas"][0][0]
            for meta in results["metadatas"][0]:
                if meta.get("article") and meta["article"] in answer_text:
                    selected_meta = meta
                    break

            image_url = selected_meta.get("image_url")

            if image_url:
                await message.answer_photo(photo=image_url)
            await message.answer(response.choices[0].message.content)

        except Exception as e:
            logging.error(f"Ошибка при обработке запроса: {e}")
            await message.answer("Извините, сейчас сервис нейросети перегружен. Попробуйте отправить запрос ещё раз через пару секунд.")

# Главная функция запуска бота
async def main():
    init_db()
    print("Бот запущен и ждёт сообщений в Telegram...")

    await bot.set_my_commands([
    BotCommand(command="start", description="Запустить бота"),
    BotCommand(command="calc", description="Калькулятор расчёта плитки"),
    BotCommand(command="cancel", description="Отменить текущее действие"),
    BotCommand(command="history", description="Показать последние расчёты")
    ])
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())