"""Консольный интерфейс; данные сохраняются после успешных изменений."""

import sys
from datetime import date

from business import (
    add_route,
    add_tourist,
    cancel_trip,
    iter_suitable_routes,
    plan_trip,
    route_summary,
    sorted_routes,
)
from storage import load_data, save_data


def input_int(prompt: str) -> int:
    value = int(input(prompt))
    if value <= 0:
        raise ValueError("Введите положительное целое число.")
    return value


def main() -> None:
    data = load_data()
    if "--demo" in sys.argv:
        for route in sorted_routes(data["routes"]):
            print(route_summary(route))
        print(f'Туристов: {len(data["tourists"])}')
        print(f'Походов: {len(data["trips"])}')
        return
    while True:
        print(
            "\n1 Маршруты | 2 Добавить маршрут | 3 Подбор | "
            "4 Турист | 5 Запись в поход | 6 Походы | 7 Отмена | 0 Выход"
        )
        try:
            command = input("> ").strip()
            if command == "0":
                break
            if command == "1":
                for route in sorted_routes(data["routes"]):
                    print(route_summary(route))
            elif command == "2":
                add_route(
                    data["routes"],
                    input("Название: "),
                    input("Регион: "),
                    float(input("Длина, км: ").replace(",", ".")),
                    input_int("Лимит группы: "),
                )
            elif command == "3":
                distance = float(input("Максимальная длина: "))
                people = input_int("Размер группы: ")
                for route in iter_suitable_routes(
                    data["routes"], distance, people
                ):
                    print(route_summary(route))
            elif command == "4":
                add_tourist(data["tourists"], input("Имя: "), input("Email: "))
            elif command == "5":
                plan_trip(
                    data,
                    input_int("ID маршрута: "),
                    input_int("ID туриста: "),
                    date.fromisoformat(input("Дата ГГГГ-ММ-ДД: ")),
                    input_int("Человек в группе: "),
                )
            elif command == "6":
                for trip in data["trips"]:
                    print(trip)
            elif command == "7":
                cancel_trip(data["trips"], input_int("ID похода: "))
            else:
                print("Неизвестная команда.")
                continue
            save_data(data)
        except (ValueError, OSError) as error:
            print(f"Ошибка: {error}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        print(f"Ошибка загрузки: {error}")
        raise SystemExit(1) from error
