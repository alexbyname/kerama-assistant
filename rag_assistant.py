import json
import chromadb
import os
from dotenv import load_dotenv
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
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

collection = chroma_client.get_or_create_collection(
    name="kerama_sanitary_ru",
    embedding_function=ru_ef
)

while True:
    query = input("Ваш вопрос: ").strip()
    if query.lower() in ["выход"]:
        break
    results = collection.query(
        query_texts=[query],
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
                "content": f"Каталог товаров:\n{context}\n\nВопрос клиента: {query}"
            }
        ]
    )

    print("\nОтвет консультанта:\n")
    print(response.choices[0].message.content)