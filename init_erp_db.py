import sqlite3

# Подключаемся к файлу базы данных (если его нет — Python создаст автоматически)
conn = sqlite3.connect("erp_mock.db")
cursor = conn.cursor()

# 1. Таблица цен и свободных остатков
cursor.execute("""
CREATE TABLE IF NOT EXISTS stock (
    article TEXT PRIMARY KEY,
    price REAL,
    free_qty INTEGER,
    warehouse TEXT
)
""")

# 2. Таблица чужих резервов
cursor.execute("""
CREATE TABLE IF NOT EXISTS reserves (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article TEXT,
    reserved_qty INTEGER,
    manager_name TEXT,
    manager_email TEXT,
    order_number TEXT,
    expires_at TEXT
)
""")

# 3. Таблица защищённых проектов
cursor.execute("""
CREATE TABLE IF NOT EXISTS projects (
    project_name TEXT PRIMARY KEY,
    developer TEXT,
    partner_name TEXT,
    manager_name TEXT,
    status TEXT
)
""")

# 4. Таблица истории отгрузок контрагентов
cursor.execute("""
CREATE TABLE IF NOT EXISTS client_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_name TEXT,
    article TEXT,
    qty INTEGER,
    price REAL,
    order_date TEXT
)
""")

# Очищаем таблицы перед наполнением (чтобы при повторном запуске не было дублей)
cursor.execute("DELETE FROM stock")
cursor.execute("DELETE FROM reserves")
cursor.execute("DELETE FROM projects")
cursor.execute("DELETE FROM client_history")

# Наполняем реалистичными данными (на базе реальных артикулов из нашего каталога)
cursor.executemany("INSERT INTO stock VALUES (?, ?, ?, ?)", [
    ("CN.wb.65", 14500.0, 12, "Нижний Новгород"),
    ("CN.wb.60", 13200.0, 4, "Москва"),
    ("CI.wb.36", 9800.0, 0, "Нижний Новгород"),
    ("BG.wb.60", 11900.0, 25, "Нижний Новгород"),
    ("BG.wb.80", 15400.0, 3, "Москва"),
])

cursor.executemany("INSERT INTO reserves (article, reserved_qty, manager_name, manager_email, order_number, expires_at) VALUES (?, ?, ?, ?, ?, ?)", [
    ("CN.wb.60", 18, "Иванов Алексей", "ivanov@company.ru", "УПП-00412", "2026-12-18"),
    ("CI.wb.36", 30, "Смирнова Елена", "smirnova@company.ru", "УПП-00489", "2026-12-16"),
    ("BG.wb.80", 15, "Иванов Алексей", "ivanov@company.ru", "УПП-00501", "2026-12-20"),
])

cursor.executemany("INSERT INTO projects VALUES (?, ?, ?, ?, ?)", [
    ("ЖК Зелёный берег", "ГК Столица Нижний", "ООО СтройИнвест", "Петров Дмитрий", "Защищён"),
    ("ЖК Аквамарин", "ГК Каркас", "ООО ЕвроРемонт", "Смирнова Елена", "Защищён"),
    ("ЖК Новая Кузнечиха", "Жилстрой-НН", "Нет", "Нет", "Свободен"),
])

cursor.executemany("INSERT INTO client_history (client_name, article, qty, price, order_date) VALUES (?, ?, ?, ?, ?)", [
    ("ООО СтройИнвест", "BG.wb.60", 40, 11200.0, "2026-10-15"),
    ("ООО СтройИнвест", "CN.wb.65", 25, 13900.0, "2026-11-02"),
    ("ООО ЕвроРемонт", "CI.wb.36", 50, 9400.0, "2026-11-20"),
])

conn.commit()
conn.close()
print("База 1С УПП (erp_mock.db) успешно создана и наполнена!")
