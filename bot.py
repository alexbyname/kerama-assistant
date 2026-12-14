import asyncio
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart

import chromadb
from openai import OpenAI

from chromadb.utils import embedding_functions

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
load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Создаём объект бота и диспетчера (маршрутизатора сообщений)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Реакция на команду /start
@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer("Привет! Я консультант Kerama Marazzi. Напишите, какую сантехнику вы ищете?")

# Реакция на любое обычное текстовое сообщение
@dp.message()
async def handle_text(message: types.Message):
       
        user_text = message.text
        
        await bot.send_chat_action(chat_id=message.chat.id, action="typing")
        
        try:
            results = collection.query(
                query_texts=[user_text],
                n_results=3
            )
            results = collection.query(
                query_texts=[user_text],
                n_results=3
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

            first_meta = results["metadatas"][0][0]
            image_url = first_meta.get("image_url")

            if image_url:
                await message.answer_photo(photo=image_url)
            await message.answer(response.choices[0].message.content)

        except Exception as e:
            print(f"Ошибка при обработке запроса: {e}")
            await message.answer("Извините, сейчас сервис нейросети перегружен. Попробуйте отправить запрос ещё раз через пару секунд.")

# Главная функция запуска бота
async def main():
    print("Бот запущен и ждёт сообщений в Telegram...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())