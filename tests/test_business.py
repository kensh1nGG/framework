"""Проверки функциональных сценариев и JSON-хранилища."""

from datetime import date

import pytest

from business import (
    add_route,
    add_tourist,
    available_places,
    cancel_trip,
    iter_suitable_routes,
    plan_trip,
)
from storage import load_data, save_data


@pytest.fixture
def data():
    state = {"routes": [], "tourists": [], "trips": []}
    add_route(state["routes"], "Озеро", "Карелия", 12.5, 8)
    add_tourist(state["tourists"], "Анна", "anna@example.test")
    add_tourist(state["tourists"], "Иван", "ivan@example.test")
    return state


def test_create_and_find(data):
    assert len(list(iter_suitable_routes(data["routes"], 15, 4))) == 1
    assert not list(iter_suitable_routes(data["routes"], 5, 4))


def test_invalid_route(data):
    with pytest.raises(ValueError):
        add_route(data["routes"], " ", "Карелия", 2, 4)
    with pytest.raises(ValueError):
        add_route(data["routes"], "Озеро", "Карелия", -2, 4)


def test_duplicate_email(data):
    with pytest.raises(ValueError):
        add_tourist(data["tourists"], "Другая Анна", "ANNA@example.test")


def test_capacity_and_cancellation(data):
    day = date(2026, 11, 8)
    trip = plan_trip(data, 1, 1, day, 6)
    assert available_places(data, 1, day) == 2
    with pytest.raises(ValueError):
        plan_trip(data, 1, 2, day, 3)
    cancel_trip(data["trips"], trip["id"])
    assert available_places(data, 1, day) == 8


def test_tourist_date_conflict(data):
    day = date(2026, 11, 8)
    plan_trip(data, 1, 1, day, 2)
    with pytest.raises(ValueError):
        plan_trip(data, 1, 1, day, 1)


def test_unknown_entity_and_negative_group(data):
    with pytest.raises(ValueError):
        plan_trip(data, 999, 1, date.today(), 1)
    with pytest.raises(ValueError):
        plan_trip(data, 1, 1, date.today(), 0)


def test_json_roundtrip(data, tmp_path):
    save_data(data, tmp_path)
    assert load_data(tmp_path) == data


def test_invalid_json_is_not_overwritten(tmp_path):
    path = tmp_path / "routes.json"
    path.write_text("{bad", encoding="utf-8")
    with pytest.raises(ValueError):
        load_data(tmp_path)
    assert path.read_text(encoding="utf-8") == "{bad"
