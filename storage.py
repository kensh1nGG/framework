"""JSON-хранилище: ошибки чтения не маскируются пустыми данными."""

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
KINDS = ("routes", "tourists", "trips")


def read_records(kind: str, directory: Path = DATA_DIR) -> list[dict]:
    if kind not in KINDS:
        raise ValueError("Неизвестный набор данных.")
    path = directory / f"{kind}.json"
    if not path.exists():
        return []
    try:
        with path.open(encoding="utf-8") as stream:
            records = json.load(stream)
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(
            f"Не удалось прочитать {path.name}: {error}"
        ) from error
    if not isinstance(records, list) or any(
        not isinstance(record, dict) for record in records
    ):
        raise ValueError(f"Ожидается список словарей: {path.name}")
    return records


def write_records(
    kind: str, records: list[dict], directory: Path = DATA_DIR
) -> None:
    if kind not in KINDS:
        raise ValueError("Неизвестный набор данных.")
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{kind}.json"
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(records, stream, ensure_ascii=False, indent=2)
    temporary.replace(path)


def load_data(directory: Path = DATA_DIR) -> dict:
    from models import Route, Tourist, Trip

    classes = {"routes": Route, "tourists": Tourist, "trips": Trip}
    try:
        return {
            kind: [cls.from_dict(row) for row in read_records(kind, directory)]
            for kind, cls in classes.items()
        }
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError(f"Некорректные данные JSON: {error}") from error


def save_data(data: dict, directory: Path = DATA_DIR) -> None:
    for kind in KINDS:
        write_records(kind, [obj.to_dict() for obj in data[kind]], directory)
