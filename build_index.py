import json
import chromadb

from chromadb.utils import embedding_functions

ru_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="paraphrase-multilingual-MiniLM-L12-v2"
)

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(
    name="kerama_sanitary_ru",
    embedding_function=ru_ef
)

def format_product_text(product: dict) -> str:
    lines = []
    lines.append(f"Название: {product.get('title', 'Без названия')}")
    lines.append(f"Артикул: {product.get('article', 'Без названия')}")

    lines.append("Характеристики:")
    for key, value in product["specifications"].items():
        lines.append(f"{key}: {value}")

    lines.append(f"Ссылка: {product.get('url', 'Без названия')}")

    description_of_product = "\n".join(lines)

    return description_of_product

with open("sanitary_catalog.json", "r", encoding="utf-8") as file:
    catalog = json.load(file)

ids = []
documents = []
metadatas = []

for i, product in enumerate(catalog):
    # Гарантируем уникальную непустую строку для ID (артикул + номер на случай дублей)
    article = str(product.get("article") or f"no_art_{i}")
    unique_id = f"{article}_{i}"

    ids.append(unique_id)
    documents.append(format_product_text(product))
    metadatas.append({
        "article": str(product.get("article") or ""),
        "title": str(product.get("title") or ""),
        "url": str(product.get("url") or ""),
        "image_url": str(product.get("image_url") or ""),
        "category": str(product.get("specifications", {}).get("Категория") or "")
    })

# Загружаем весь каталог в базу за один раз
collection.upsert(
    ids=ids,
    documents=documents,
    metadatas=metadatas
)

print("Всего в базе:", collection.count())