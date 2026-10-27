"""Проверки SQL-слоя, импорта и выдачи в Django."""

import json
import sqlite3

import pytest
from django.test import Client

from db.database import connect, fetch_all, fetch_one, load_queries
from db.import_json import import_data
from storage import DATA_DIR


def test_import_counts_and_idempotence(database):
    assert import_data(target=database) == {
        "routes": 6,
        "tourists": 3,
        "trips": 5,
    }
    with connect() as connection:
        assert (
            connection.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        )
        assert not connection.execute("PRAGMA foreign_key_check").fetchall()


def test_foreign_keys_and_check_constraints():
    with connect() as connection:
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        with pytest.raises(sqlite3.IntegrityError):
            with connection:
                connection.execute(
                    "INSERT INTO trips VALUES(99,999,1,'2026-11-15',1,0)"
                )
        with pytest.raises(sqlite3.IntegrityError):
            with connection:
                connection.execute(
                    "UPDATE routes SET distance_km=0 WHERE id=1"
                )


def test_all_queries_and_named_results():
    params = {
        "routes_by_distance": (15,),
        "routes_by_status": (1,),
        "trip_detail": (1,),
        "available_routes": ("2026-11-08", 4),
        "popular_routes": (2,),
        "route_detail": (1,),
        "route_trips": (1,),
    }
    assert len(load_queries()) == 14
    for name in load_queries():
        rows = fetch_all(name, params.get(name, ()))
        assert isinstance(rows, list)
        if rows:
            assert isinstance(rows[0], sqlite3.Row)
    assert fetch_one("route_count")["total_routes"] == 6


def test_availability_uses_capacity_and_ignores_cancellation():
    rows = fetch_all("available_routes", ("2026-11-08", 4))
    assert 1 not in {row["id"] for row in rows}
    rows = fetch_all("available_routes", ("2026-11-08", 3))
    assert 1 in {row["id"] for row in rows}
    assert 4 not in {row["id"] for row in rows}


def test_sql_injection_is_a_value():
    assert fetch_one("route_detail", ("1 OR 1=1",)) is None


def test_import_rolls_back_on_invalid_reference(tmp_path, database):
    source = tmp_path / "broken"
    source.mkdir()
    for name in ("routes", "tourists", "trips"):
        text = (DATA_DIR / f"{name}.json").read_text(encoding="utf-8")
        rows = json.loads(text)
        if name == "trips":
            rows[0]["route_id"] = 999
        (source / f"{name}.json").write_text(
            json.dumps(rows, ensure_ascii=False), encoding="utf-8"
        )
    with pytest.raises(sqlite3.IntegrityError):
        import_data(source, database)
    assert len(fetch_all("trip_list")) == 5


@pytest.mark.parametrize(
    "url",
    [
        "/tourists/",
        "/search/?date=2026-11-08&people=4",
        "/stats/",
        "/routes/?max_distance=15",
        "/routes/?open=1",
    ],
)
def test_sql_pages(url):
    assert Client().get(url).status_code == 200


@pytest.mark.parametrize(
    "url",
    [
        "/search/?date=bad",
        "/search/?people=-1",
        "/routes/?max_distance=NaN",
        "/stats/?minimum=0",
    ],
)
def test_invalid_search_parameters(url):
    assert Client().get(url).status_code == 400
