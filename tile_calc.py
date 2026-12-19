import math
import json

def find_tile(article: str) -> dict | None:
    q = article.strip().lower()
    try:
        with open("tiles_catalog.json", "r", encoding="utf-8") as f:
            list_of_tiles = json.load(f)
    except FileNotFoundError:
        list_of_tiles = []

    for tile in list_of_tiles:
        if tile.get("article", "").strip().lower() == q:
            return tile

    return None

def calculate_order(area, box_area, reserve_percent=10, price_per_sqm=None) -> dict:
    fin_area = round(area*(1+(reserve_percent/100)), 2)
    boxes = math.ceil(fin_area/box_area)
    bought_area = round(boxes*box_area, 2)
    
    return {
    "total_area": fin_area,
    "boxes": boxes,
    "bought_area": bought_area,
    "total_price": round(bought_area * price_per_sqm, 2) if price_per_sqm else None
}

if __name__ == "__main__":

    while True:
        txt_user_area = input("площадь поверхности в м² ").strip().replace(",", ".")
        txt_user_box_area = input("площадь одной коробки плитки в м² ").strip().replace(",", ".")
        txt_user_reserve_percent = input("запас на подрезку в процентах² ").strip().replace(",", ".")


        try:
            user_area = float(txt_user_area)
            user_box_area = float(txt_user_box_area)
            user_reserve_percent = float(txt_user_reserve_percent) if txt_user_reserve_percent else 10.0
            if user_box_area <= 0 or user_area <= 0:
                raise ZeroDivisionError()
            break
        except (ValueError):
            print("Ошибка! Введите только число (например, 15.5)")
        except (ZeroDivisionError):
            print("Ошибка! Площадь коробки и площадь клиента не могут быть равны нулю или меньше нуля!")        


    try:
        with open("calc_history.json", "r", encoding="utf-8") as f:
            history = json.load(f)
    except FileNotFoundError:
        history = []

    order = calculate_order(user_area, user_box_area, user_reserve_percent)
    history.append(order)

    print(f"\nИтог расчёта: площадь с запасом — {order['total_area']} м² | Нужно коробок: {order['boxes']} шт. (всего {order['bought_area']} м²)")

    with open("calc_history.json", "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)