"""Локальная реализация проекта «Холодильник» по описанию из PDF."""

from datetime import date, timedelta
from decimal import Decimal, InvalidOperation


def add(
    items: dict, title: str, quantity: str, expiration_date: str | None = None
) -> None:
    title = title.strip()
    try:
        value = Decimal(str(quantity))
    except InvalidOperation as error:
        raise ValueError("Количество должно быть числом.") from error
    if not title or not value.is_finite() or value <= 0:
        raise ValueError("Укажите продукт и положительное количество.")
    expiry = date.fromisoformat(expiration_date) if expiration_date else None
    batches = items.setdefault(title, [])
    for batch in batches:
        if batch["expiration_date"] == expiry:
            batch["amount"] += value
            return
    batches.append({"amount": value, "expiration_date": expiry})


def add_by_note(items: dict, note: str) -> None:
    parts = note.split()
    if len(parts) < 2:
        raise ValueError("Формат: название количество [ГГГГ-ММ-ДД].")
    expiry = None
    try:
        expiry = date.fromisoformat(parts[-1]).isoformat()
    except ValueError:
        pass
    if expiry:
        parts.pop()
    if len(parts) < 2:
        raise ValueError("Не указаны название и количество.")
    quantity = parts.pop()
    add(items, " ".join(parts), quantity, expiry)


def find(items: dict, needle: str) -> list[str]:
    return [name for name in items if needle.casefold() in name.casefold()]


def amount(items: dict, needle: str) -> Decimal:
    return sum(
        (
            batch["amount"]
            for name in find(items, needle)
            for batch in items[name]
        ),
        start=Decimal("0"),
    )


def expire(
    items: dict, in_advance_days: int = 0, today: date | None = None
) -> list[tuple[str, Decimal]]:
    if in_advance_days < 0:
        raise ValueError("Количество дней не может быть отрицательным.")
    limit = (today or date.today()) + timedelta(days=in_advance_days)
    result = []
    for name, batches in items.items():
        total = sum(
            (
                batch["amount"]
                for batch in batches
                if batch["expiration_date"]
                and batch["expiration_date"] <= limit
            ),
            start=Decimal("0"),
        )
        if total:
            result.append((name, total))
    return result


if __name__ == "__main__":
    goods = {}
    add_by_note(goods, "Молоко 1.5 2026-10-30")
    add(goods, "Сыр", "0.3")
    print(goods)
    print("Молоко:", amount(goods, "мол"))
    print("Истекает:", expire(goods, today=date(2026, 10, 30)))
