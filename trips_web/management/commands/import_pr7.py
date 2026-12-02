"""Однократный перенос из ПР7 в новую базу без изменения источника."""

import sqlite3
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from routes_web.models import Route
from trips_web.models import Tourist, Trip


class Command(BaseCommand):
    help = "Перенести данные ПР7 в пустую ORM-базу с сохранением ID и связей"

    def add_arguments(self, parser):
        parser.add_argument(
            "--source",
            type=Path,
            default=settings.BASE_DIR / "data" / "tourism.sqlite",
        )

    def handle(self, *args, **options):
        source = options["source"].resolve()
        if source == Path(settings.DATABASES["default"]["NAME"]).resolve():
            raise CommandError("Источник и целевая база должны различаться.")
        if any(model.objects.exists() for model in (Route, Tourist, Trip)):
            raise CommandError(
                "Целевая база не пуста. Повторный импорт запрещён."
            )
        try:
            connection = sqlite3.connect(
                source.as_uri() + "?mode=ro", uri=True
            )
            connection.row_factory = sqlite3.Row
            try:
                rows = {
                    name: [
                        dict(row)
                        for row in connection.execute(f"SELECT * FROM {name}")
                    ]
                    for name in ("routes", "tourists", "trips")
                }
            finally:
                connection.close()
            with transaction.atomic():
                for name, model in [
                    ("routes", Route),
                    ("tourists", Tourist),
                    ("trips", Trip),
                ]:
                    for row in rows[name]:
                        if name == "trips":
                            row["status"] = (
                                "cancelled"
                                if row.pop("is_cancelled")
                                else "active"
                            )
                        obj = model(**row)
                        obj.full_clean()
                        obj.save(force_insert=True)
                    if model.objects.count() != len(rows[name]):
                        raise ValueError("Не совпало число записей.")
        except (sqlite3.Error, ValueError) as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(
            self.style.SUCCESS(
                "Перенесено: " + str({n: len(r) for n, r in rows.items()})
            )
        )
