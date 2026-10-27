"""Подключение к самостоятельной SQLite БД через sqlite3."""

import re
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "tourism.sqlite"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"
QUERIES_PATH = BASE_DIR / "sql" / "queries.sql"


@contextmanager
def connect(path: Path | None = None) -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(path or DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
    finally:
        connection.close()


def initialize(path: Path | None = None) -> None:
    destination = path or DB_PATH
    destination.parent.mkdir(parents=True, exist_ok=True)
    with connect(destination) as connection:
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))


def load_queries() -> dict[str, str]:
    source = QUERIES_PATH.read_text(encoding="utf-8")
    blocks = re.split(r"(?m)^-- name: (\w+)\s*$", source)
    return {
        blocks[index]: blocks[index + 1].strip()
        for index in range(1, len(blocks), 2)
    }


def fetch_all(name: str, params: tuple = ()) -> list[sqlite3.Row]:
    query = load_queries()[name]
    with connect() as connection:
        return connection.execute(query, params).fetchall()


def fetch_one(name: str, params: tuple = ()) -> sqlite3.Row | None:
    rows = fetch_all(name, params)
    return rows[0] if rows else None
