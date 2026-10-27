"""Проверки функций начального этапа."""

import pytest

from planning import difficulty_label, estimate_minutes, season_status


def test_time_rounds_up():
    assert estimate_minutes(12.5, 4) == 188


def test_time_rejects_zero_speed():
    with pytest.raises(ValueError):
        estimate_minutes(12.5, 0)


def test_difficulty_boundaries():
    assert difficulty_label(10, 300) == "лёгкий"
    assert difficulty_label(10.1, 300) == "средний"
    assert difficulty_label(21, 100) == "сложный"


def test_negative_elevation():
    with pytest.raises(ValueError):
        difficulty_label(5, -1)


def test_seasons():
    assert "Без зимнего" in season_status(1)
    assert "прогноз" in season_status(10)
    assert "зимние" in season_status(12, True)


def test_invalid_month():
    with pytest.raises(ValueError):
        season_status(13)
