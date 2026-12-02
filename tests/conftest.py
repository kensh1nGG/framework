"""Изолированная SQL-база для каждого теста итогового этапа."""

import pytest

from db import database as sql_database
from db.import_json import import_data


@pytest.fixture(autouse=True)
def database(tmp_path, monkeypatch):
    path = tmp_path / "test.sqlite"
    import_data(target=path)
    monkeypatch.setattr(sql_database, "DB_PATH", path)
    return path


@pytest.fixture(autouse=True)
def orm_seed(db):
    import json
    from django.conf import settings
    from routes_web.models import Route
    from trips_web.models import Tourist, Trip

    for name, model in [
        ("routes", Route),
        ("tourists", Tourist),
        ("trips", Trip),
    ]:
        rows = json.loads(
            (settings.BASE_DIR / "data" / f"{name}.json").read_text(
                encoding="utf-8"
            )
        )
        if name == "trips":
            for row in rows:
                row["status"] = (
                    "cancelled" if row.pop("is_cancelled") else "active"
                )
        for row in rows:
            model.objects.create(**row)
