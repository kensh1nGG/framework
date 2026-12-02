"""Рабочий веб-слой использует Django ORM."""

from django.db.models import F, Q, Sum, Value
from django.db.models.functions import Coalesce
from routes_web.models import Route


def available_routes(day, people):
    return (
        Route.objects.filter(is_open=True)
        .annotate(
            used=Coalesce(
                Sum(
                    "trips__people",
                    filter=Q(trips__date=day, trips__is_cancelled=False),
                ),
                Value(0),
            ),
        )
        .annotate(remaining_places=F("max_people") - F("used"))
        .filter(remaining_places__gte=people)
    )
