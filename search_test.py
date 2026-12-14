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

query = "накладная"
results = collection.query(
    query_texts=[query],
    n_results=3,
    where={"category": "Раковины"}
)

found_ids = results["ids"][0]
found_docs = results["documents"][0]
found_metas = results["metadatas"][0]
found_distances = results["distances"][0]

# Выводим найденные товары
for i in range(len(found_ids)):
    print(f"Товар #{i + 1} (дистанция: {found_distances[i]:.2f})")
    print("Название:", found_metas[i]["title"])
    print("Ссылка:", found_metas[i]["url"])
    print("-" * 30)