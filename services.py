"""Единый адаптер существующей объектной модели и JSON для веб-слоя."""

from business import get_record
from storage import load_data


def get_state() -> dict:
    return load_data()


def get_route(route_id: int):
    return get_record(get_state()["routes"], route_id)


def trip_cards() -> list[dict]:
    state = get_state()
    cards = []
    for trip in state["trips"]:
        route = get_record(state["routes"], trip.route_id)
        tourist = get_record(state["tourists"], trip.tourist_id)
        cards.append(
            {
                "id": trip.id,
                "route_id": route.id,
                "route_name": route.name,
                "tourist_name": tourist.name,
                "date": trip.date,
                "people": trip.people,
                "is_cancelled": trip.is_cancelled,
            }
        )
    return cards
