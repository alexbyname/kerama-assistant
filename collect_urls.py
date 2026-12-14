import json
from bs4 import BeautifulSoup


def parse_local_sitemap(filename: str) -> list[str]:
    # 1. Открываем локальный файл sitemap.xml с диска
    with open(filename, "r", encoding="utf-8") as file:
        xml_content = file.read()

    # 2. Превращаем текст в дерево тегов
    soup = BeautifulSoup(xml_content, "lxml")
    loc_tags = soup.find_all("loc")

    product_urls = []
    category_stats = {}  # Словарь для подсчета товаров в каждой категории

    # 3. Перебираем все найденные теги <loc>
    for tag in loc_tags:
        url = tag.get_text(strip=True)

        # Разбиваем ссылку на кусочки по символу '/'
        # Пример: 'https://kerama-marazzi.com'
        # даст список: ['https:', '', 'kerama-marazzi.com', 'catalog', 'sinks', 'bg_wb_100', '']
        parts = url.split("/")

        # Проверяем: 4-й элемент (индекс 3) это 'catalog', а 6-й (индекс 5) не пустой (есть артикул)
        if len(parts) >= 6 and parts[3] == "catalog" and parts[5] != "":
            category = parts[4]  # Название раздела (например, 'sinks' или 'gres')
            product_urls.append(url)

            # Считаем статистику по категориям:
            # берем текущее число для этой категории (если еще нет — 0) и прибавляем 1
            current_count = category_stats.get(category, 0)
            category_stats[category] = current_count + 1

    # Выводим наглядную сводку по всему каталогу
    print(f"Всего найдено товаров в каталоге: {len(product_urls)}\n")
    print("--- Разбивка по категориям ---")
    for cat_name, count in category_stats.items():
        print(f"  {cat_name}: {count} шт.")

    return product_urls


if __name__ == "__main__":
    urls = parse_local_sitemap("sitemap.xml")

    # 4. Сохраняем чистый список ссылок в JSON-файл
    with open("catalog_urls.json", "w", encoding="utf-8") as out_file:
        json.dump(urls, out_file, ensure_ascii=False, indent=2)

    print("\nГотово! Все ссылки сохранены в catalog_urls.json")