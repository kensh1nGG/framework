"""ПР1: три небольших сценария учёта туристического маршрута."""

import sys

from planning import difficulty_label, estimate_minutes, season_status


def main() -> None:
    if "--demo" in sys.argv:
        name = "Тропа к лесному озеру"
        distance = 12.5
        speed = 4.0
        elevation = 220
        month = 10
    else:
        name = input("Название маршрута: ").strip()
        distance = float(input("Длина, км: ").replace(",", "."))
        speed = float(input("Скорость, км/ч: ").replace(",", "."))
        elevation = int(input("Набор высоты, м: "))
        month = int(input("Месяц похода: "))
    if not name:
        raise ValueError("Название не должно быть пустым.")
    print(f"Маршрут: {name}")
    print(f"Время движения: {estimate_minutes(distance, speed)} мин")
    print(f"Сложность: {difficulty_label(distance, elevation)}")
    print(season_status(month))


if __name__ == "__main__":
    main()
