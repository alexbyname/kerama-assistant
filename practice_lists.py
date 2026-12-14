items = [
    {"article": "BA.01", "title": "Бачок накладной", "stock": 120},
    {"article": "CN.wb.65", "title": "Раковина накладная 65", "stock": 0},
    {"article": "CI.wb.36", "title": "Раковина накладная 36", "stock": 45},
]

for item in items:
    if item["stock"] > 0 and "раковина" in item["title"].lower(): 
        print(f"{item['title']} - остаток: {item['stock']}")