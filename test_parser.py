import json
import httpx
import time
from bs4 import BeautifulSoup

URL = "https://kerama-marazzi.com/catalog/sinks/kmelwb51gwh1lh/"
BASE_URL = "https://kerama-marazzi.com"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def parse_product_page(url: str) -> dict:
    with httpx.Client(headers=HEADERS, follow_redirects=True, timeout=15.0) as client:
        for attempt in range(3):
            try:
                response = client.get(url, timeout=15.0)
                break
            except httpx.TimeoutException:
                print(f"Таймаут, пробую снова ({attempt + 1}/3)...")
            time.sleep(3)

    response.raise_for_status()  # Выбросит ошибку, если статус не 200 (аналог Exception в Java)
    soup = BeautifulSoup(response.text, "lxml")

    # 1. Название и артикул
    title_tag = soup.find("h1", class_="item__title")
    title = title_tag.get_text(strip=True) if title_tag else ""

    serial_tag = soup.find("div", class_="item__serial-number")
    serial = serial_tag.get_text(strip=True) if serial_tag else ""
    
    image_url = ""
    # Ищем первое полноразмерное фото из галереи карточки (/resize/w2048/upload/iblock/...)
    for img in soup.select("img"):
        src = img.get("src", "").strip()
        if "/resize/w2048/upload/iblock/" in src:
            image_url = src if src.startswith("http") else f"https://kerama-marazzi.com{src}"
            break

    # 2. Собираем все характеристики в словарь (HashMap)
    specs = {}
    rows = soup.find_all("div", class_="options__row")
    for row in rows:
        name_tag = row.find("div", class_="options__t")
        val_tag = row.find("div", class_="options__d")
        if name_tag and val_tag:
            key = name_tag.get_text(strip=True).rstrip(":")
            value = val_tag.get_text(strip=True)
            specs[key] = value

    # 3. Собираем ссылки на PDF-документы и схемы
    documents = []
    for doc_link in soup.find_all("a", class_="document"):
        href = doc_link.get("href", "")
        doc_title = doc_link.get_text(strip=True)
        if href:
            full_url = BASE_URL + href if href.startswith("/") else href
            documents.append({"title": doc_title, "url": full_url})

    # 4. Собираем итоговую структуру товара
    product_data = {
        "url": url,
        "article": serial,
        "title": title,
        "specifications": specs,
        "documents": documents,
        "image_url": image_url,
    }
    return product_data


if __name__ == "__main__":
    data = parse_product_page(URL)
    # Красиво печатаем результат в формате JSON прямо в консоль
    print(json.dumps(data, ensure_ascii=False, indent=2))
    with open("sink.json", "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)