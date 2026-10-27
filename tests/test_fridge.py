"""Локальные проверки проекта «Холодильник»."""

from datetime import date
from decimal import Decimal

import pytest

from workshop.fridge import add, add_by_note, amount, expire, find


def test_fridge_decimal_and_search():
    goods = {}
    add(goods, "Молоко", "0.1")
    add(goods, "Молоко", "0.2")
    assert amount(goods, "МОЛ") == Decimal("0.3")
    assert find(goods, "мол") == ["Молоко"]


def test_fridge_note_and_expiry():
    goods = {}
    add_by_note(goods, "Сыр мягкий 0.5 2026-10-30")
    add(goods, "Соль", "1")
    assert expire(goods, today=date(2026, 10, 30)) == [
        ("Сыр мягкий", Decimal("0.5"))
    ]


def test_fridge_invalid():
    with pytest.raises(ValueError):
        add({}, "Сыр", "-1")
    with pytest.raises(ValueError):
        add({}, "Сыр", "NaN")
    with pytest.raises(ValueError):
        add_by_note({}, "Молоко")
