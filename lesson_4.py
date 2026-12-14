catalog = [
    {"article": "A1", "title": "Унитаз подвесной", "width": 52},
    {"article": "A2", "title": "Унитаз напольный", "width": 64},
    {"article": "A3", "title": "Унитаз компакт", "width": 50},
]

def search_products(items, keyword, max_width):
    found_items = []
    for item in items:
        if keyword in item["title"].lower() and item["width"] <= max_width:
            found_items.append(item)
    return found_items

res1 = search_products(catalog, "подвесн", 55)
res2 = search_products(catalog, "унитаз", 65)

print(len(res1))
print(len(res2))