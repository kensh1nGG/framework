"""Начальные расчёты туристического маршрута из ПР1."""

from math import ceil


def estimate_minutes(distance_km: float, speed_kmh: float = 4.0) -> int:
    """Рассчитать время движения без привалов."""
    if distance_km <= 0 or speed_kmh <= 0:
        raise ValueError("Длина и скорость должны быть положительными.")
    return ceil(distance_km / speed_kmh * 60)


def difficulty_label(distance_km: float, elevation_m: int) -> str:
    """Определить учебную категорию сложности по двум параметрам."""
    if distance_km <= 0 or elevation_m < 0:
        raise ValueError("Проверьте длину маршрута и набор высоты.")
    if distance_km > 20 or elevation_m > 800:
        return "сложный"
    if distance_km > 10 or elevation_m > 300:
        return "средний"
    return "лёгкий"


def season_status(month: int, winter_equipment: bool = False) -> str:
    """Вернуть рекомендацию по сезону для учебного примера."""
    if not 1 <= month <= 12:
        raise ValueError("Месяц должен быть от 1 до 12.")
    if month <= 3 or month >= 11:
        if winter_equipment:
            return "Нужно проверить зимние условия и прогноз."
        return "Без зимнего снаряжения маршрут не рекомендован."
    return "Перед выходом проверьте прогноз и состояние маршрута."
