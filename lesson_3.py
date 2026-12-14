catalog = [
    {"article": "A1", "title": "Унитаз подвесной", "width": 52},
    {"article": "A2", "title": "Унитаз напольный", "width": 64},
    {"article": "A3", "title": "Унитаз компакт", "width": 50},
]

found_items = []

for item in catalog:
    if "подвесн" in item["title".lower()] and item["width"] <= 55:
        found_items.append(item)

print(len(found_items))
for item1 in found_items:
    print (item1["article"])
