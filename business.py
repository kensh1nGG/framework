"""Сценарии над коллекциями объектов, сохранённые из ПР2."""

from datetime import date
from typing import Iterator

from models import Entity, Route, Tourist, Trip


def next_id(records: list[Entity]) -> int:
    return max((record.id for record in records), default=0) + 1


def get_record(records: list[Entity], record_id: int) -> Entity:
    for record in records:
        if record.id == record_id:
            return record
    raise ValueError("Объект не найден.")


def add_route(
    routes: list[Route],
    name: str,
    region: str,
    distance_km: float,
    max_people: int,
    difficulty: str = "лёгкий",
    description: str = "",
) -> Route:
    route = Route(
        next_id(routes),
        name,
        region,
        distance_km,
        max_people,
        difficulty,
        description=description,
    )
    routes.append(route)
    return route


def add_tourist(tourists: list[Tourist], name: str, email: str) -> Tourist:
    if any(item.email.casefold() == email.casefold() for item in tourists):
        raise ValueError("Email уже зарегистрирован.")
    tourist = Tourist(next_id(tourists), name, email)
    tourists.append(tourist)
    return tourist


def available_places(data: dict, route_id: int, trip_date: date) -> int:
    route = get_record(data["routes"], route_id)
    used = sum(
        trip.people
        for trip in data["trips"]
        if trip.route_id == route_id
        and trip.date == trip_date
        and trip.is_active
    )
    return route.max_people - used


def plan_trip(
    data: dict, route_id: int, tourist_id: int, trip_date: date, people: int
) -> Trip:
    route = get_record(data["routes"], route_id)
    get_record(data["tourists"], tourist_id)
    if people <= 0 or not route.is_open:
        raise ValueError("Проверьте размер группы и доступность маршрута.")
    if available_places(data, route_id, trip_date) < people:
        raise ValueError("Недостаточно мест на выбранную дату.")
    if any(
        trip.tourist_id == tourist_id
        and trip.date == trip_date
        and trip.is_active
        for trip in data["trips"]
    ):
        raise ValueError("Турист уже записан на эту дату.")
    trip = Trip(
        next_id(data["trips"]), route_id, tourist_id, trip_date, people
    )
    data["trips"].append(trip)
    return trip


def cancel_trip(trips: list[Trip], trip_id: int) -> None:
    get_record(trips, trip_id).cancel()


def iter_suitable_routes(
    routes: list[Route], max_distance: float, people: int
) -> Iterator[Route]:
    for route in routes:
        if route.is_suitable(max_distance, people):
            yield route


def route_summary(route: Route) -> str:
    return f"{route.id}. {route} / от {route.walking_minutes()} мин"


def sorted_routes(routes: list[Route]) -> list[Route]:
    return sorted(routes, key=lambda route: route.distance_km)
