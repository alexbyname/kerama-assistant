import json
import time
from test_parser import parse_product_page

with open("catalog_urls.json", "r", encoding="utf-8") as file:
    catalog_urls = json.load(file)
    
urls = []

for url in catalog_urls:
    if "/bide/" in url or "/sinks/" in url or "/toilet-bowls/" in url:
        urls.append(url)

results = []

for url in urls:
    try:
        product_data = parse_product_page(url)
        results.append(product_data)
        print(f"[{len(results)}/{len(urls)}] {product_data['article']}")
        with open("sanitary_catalog.json", "w", encoding="utf-8") as file:
            json.dump(results, file, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Ошибка на {url}: {e}")
    time.sleep(1)