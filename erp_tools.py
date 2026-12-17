import sqlite3

DB_PATH = "erp_mock.db"

def get_stock_and_reserves(article: str) -> str:
    """Проверяет свободный остаток, цену и чужие резервы по артикулу."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Ищем свободный остаток и цену
    cursor.execute("SELECT price, free_qty, warehouse FROM stock WHERE article = ?", (article,))
    stock_row = cursor.fetchone()

    # 2. Ищем все чужие резервы по этому артикулу
    cursor.execute(
        "SELECT reserved_qty, manager_name, manager_email, order_number, expires_at FROM reserves WHERE article = ?",
        (article,)
    )
    reserve_rows = cursor.fetchall()
    conn.close()

    if not stock_row and not reserve_rows:
        return f"По артикулу {article} данных в 1С УПП не найдено."

    lines = [f"📦 Данные 1С УПП по артикулу {article}:"]
    if stock_row:
        price, free_qty, warehouse = stock_row
        lines.append(f"• Цена: {price} руб. | Свободно на складе ({warehouse}): {free_qty} шт.")

    if reserve_rows:
        lines.append("• В резерве у коллег:")
        for qty, mgr, email, order_num, exp in reserve_rows:
            lines.append(f"  - {qty} шт. | Менеджер: {mgr} ({email}) | Заказ: {order_num} до {exp}")
    else:
        lines.append("• Чужих резервов нет.")

    return "\n".join(lines)


def check_project_protection(project_name: str) -> str:
    """Проверяет, стоит ли защита на строительном объекте."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Ищем по частичному совпадению (например, "Зелёный берег" найдёт "ЖК Зелёный берег")
    cursor.execute(
        "SELECT project_name, developer, partner_name, manager_name, status FROM projects WHERE project_name LIKE ?",
        (f"%{project_name}%",)
    )
    row = cursor.fetchone()
    conn.close()

    if not row:
        return f"Объект '{project_name}' в реестре защит не найден — можно ставить защиту."

    proj, dev, partner, mgr, status = row
    if status == "Защищён":
        return f"🛡 Объект: {proj} (Застройщик: {dev}) — ЗАЩИЩЁН за партнёром '{partner}' (менеджер: {mgr})."
    return f"✅ Объект: {proj} (Застройщик: {dev}) — СВОБОДЕН для защиты."


def get_client_history(client_name: str) -> str:
    """Подтягивает историю прошлых отгрузок контрагента."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT client_name, article, qty, price, order_date FROM client_history WHERE client_name LIKE ?",
        (f"%{client_name}%",)
    )
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return f"История отгрузок по клиенту '{client_name}' не найдена (новый контрагент)."

    lines = [f"📋 История отгрузок клиента ({rows[0][0]}):"]
    for _, art, qty, price, date in rows:
        lines.append(f"• {date}: арт. {art} — {qty} шт. по {price} руб.")
    return "\n".join(lines)


if __name__ == "__main__":
    # Быстрый локальный тест наших инструментов
    print(get_stock_and_reserves("CN.wb.60"))
    print("-" * 40)
    print(check_project_protection("Зелёный берег"))
    print("-" * 40)
    print(get_client_history("СтройИнвест"))
