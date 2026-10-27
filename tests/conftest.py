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
