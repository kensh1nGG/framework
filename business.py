"""Функциональные сценарии ПР2 над коллекциями словарей."""

from datetime import date
from typing import Iterator

from planning import estimate_minutes


def next_id(records: list[dict]) -> int:
    return max((record["id"] for record in records), default=0) + 1


def get_record(records: list[dict], record_id: int) -> dict:
    for record in records:
        if record["id"] == record_id:
            return record
    raise ValueError("Объект не найден.")


def add_route(
    routes: list[dict],
    name: str,
    region: str,
    distance_km: float,
    max_people: int,
    difficulty: str = "лёгкий",
    description: str = "",
) -> dict:
    if not name.strip() or not region.strip():
        raise ValueError("Укажите название и регион.")
    if distance_km <= 0 or max_people <= 0:
        raise ValueError("Длина и вместимость должны быть положительными.")
    record = {
        "id": next_id(routes),
        "name": name.strip(),
        "region": region.strip(),
        "distance_km": distance_km,
        "max_people": max_people,
        "difficulty": difficulty,
        "is_open": True,
        "description": description,
    }
    routes.append(record)
    return record


def add_tourist(tourists: list[dict], name: str, email: str) -> dict:
    if not name.strip() or "@" not in email:
        raise ValueError("Укажите имя и корректный email.")
    if any(item["email"].casefold() == email.casefold() for item in tourists):
        raise ValueError("Email уже зарегистрирован.")
    record = {"id": next_id(tourists), "name": name.strip(), "email": email}
    tourists.append(record)
    return record


def available_places(data: dict, route_id: int, trip_date: date) -> int:
    route = get_record(data["routes"], route_id)
    used = sum(
        trip["people"]
        for trip in data["trips"]
        if trip["route_id"] == route_id
        and trip["date"] == trip_date.isoformat()
        and not trip["is_cancelled"]
    )
    return route["max_people"] - used


def plan_trip(
    data: dict, route_id: int, tourist_id: int, trip_date: date, people: int
) -> dict:
    route = get_record(data["routes"], route_id)
    get_record(data["tourists"], tourist_id)
    if people <= 0 or not route["is_open"]:
        raise ValueError("Проверьте размер группы и доступность маршрута.")
    if available_places(data, route_id, trip_date) < people:
        raise ValueError("Недостаточно мест на выбранную дату.")
    if any(
        trip["tourist_id"] == tourist_id
        and trip["date"] == trip_date.isoformat()
        and not trip["is_cancelled"]
        for trip in data["trips"]
    ):
        raise ValueError("Турист уже записан на эту дату.")
    trip = {
        "id": next_id(data["trips"]),
        "route_id": route_id,
        "tourist_id": tourist_id,
        "date": trip_date.isoformat(),
        "people": people,
        "is_cancelled": False,
    }
    data["trips"].append(trip)
    return trip


def cancel_trip(trips: list[dict], trip_id: int) -> None:
    get_record(trips, trip_id)["is_cancelled"] = True


def iter_suitable_routes(
    routes: list[dict], max_distance: float, people: int
) -> Iterator[dict]:
    for route in routes:
        if (
            route["is_open"]
            and route["distance_km"] <= max_distance
            and route["max_people"] >= people
        ):
            yield route


def route_summary(route: dict) -> str:
    minutes = estimate_minutes(route["distance_km"])
    return (
        f'{route["id"]}. {route["name"]} / {route["region"]} / '
        f'{route["distance_km"]} км / от {minutes} мин'
    )


def sorted_routes(routes: list[dict]) -> list[dict]:
    return sorted(routes, key=lambda route: route["distance_km"])
