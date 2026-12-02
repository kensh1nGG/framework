from django.core.management.base import BaseCommand
from django.db import connection
from django.test.utils import CaptureQueriesContext
from trips_web.models import Trip


class Command(BaseCommand):
    help = "Сравнение фактических запросов с JOIN и без него"

    def handle(self, *args, **options):
        for name, query in [
            ("Без оптимизации", Trip.objects.all()),
            ("select_related", Trip.objects.with_details()),
        ]:
            with CaptureQueriesContext(connection) as captured:
                rows = [(trip.route.name, trip.tourist.name) for trip in query]
            self.stdout.write(
                f"{name}: {len(captured)} запросов, {len(rows)} строк"
            )
        query = Trip.objects.active().with_details()
        self.stdout.write(str(query.query))
        self.stdout.write(query.explain())
