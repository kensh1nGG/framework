"""Транзакционный перенос объектов из прежних JSON в SQLite."""

from pathlib import Path

from db.database import DB_PATH, connect, initialize
from storage import DATA_DIR, load_data


def import_data(
    source: Path = DATA_DIR, target: Path | None = None
) -> dict[str, int]:
    state = load_data(source)
    destination = target or DB_PATH
    initialize(destination)
    with connect(destination) as connection:
        with connection:
            for route in state["routes"]:
                connection.execute(
                    """INSERT INTO routes VALUES(?,?,?,?,?,?,?,?)
                    ON CONFLICT(id) DO UPDATE SET
                    name=excluded.name,region=excluded.region,
                    distance_km=excluded.distance_km,
                    max_people=excluded.max_people,
                    difficulty=excluded.difficulty,is_open=excluded.is_open,
                    description=excluded.description""",
                    (
                        route.id,
                        route.name,
                        route.region,
                        route.distance_km,
                        route.max_people,
                        route.difficulty,
                        int(route.is_open),
                        route.description or None,
                    ),
                )
            for tourist in state["tourists"]:
                connection.execute(
                    """INSERT INTO tourists VALUES(?,?,?)
                    ON CONFLICT(id) DO UPDATE SET
                    name=excluded.name,email=excluded.email""",
                    (tourist.id, tourist.name, tourist.email),
                )
            for trip in state["trips"]:
                connection.execute(
                    """INSERT INTO trips VALUES(?,?,?,?,?,?)
                    ON CONFLICT(id) DO UPDATE SET
                    route_id=excluded.route_id,tourist_id=excluded.tourist_id,
                    date=excluded.date,people=excluded.people,
                    is_cancelled=excluded.is_cancelled""",
                    (
                        trip.id,
                        trip.route_id,
                        trip.tourist_id,
                        trip.date.isoformat(),
                        trip.people,
                        int(trip.is_cancelled),
                    ),
                )
            overbooked = connection.execute(
                """SELECT r.id FROM routes r JOIN trips t
                ON t.route_id=r.id AND t.is_cancelled=0
                GROUP BY r.id,t.date HAVING SUM(t.people)>r.max_people"""
            ).fetchone()
            if overbooked:
                raise ValueError("Импорт превысил лимит группы на дату.")
        counts = {
            "routes": connection.execute(
                "SELECT COUNT(*) FROM routes"
            ).fetchone()[0],
            "tourists": connection.execute(
                "SELECT COUNT(*) FROM tourists"
            ).fetchone()[0],
            "trips": connection.execute(
                "SELECT COUNT(*) FROM trips"
            ).fetchone()[0],
        }
    return counts


if __name__ == "__main__":
    print(import_data())
