from datetime import date
import pytest
from django.core.exceptions import ValidationError
from django.db.models.deletion import ProtectedError
from django.test import Client
from routes_web.models import Route
from trips_web.models import Tourist, Trip
from services import available_routes


def test_orm_counts_and_relations():
    assert (
        Route.objects.count(),
        Tourist.objects.count(),
        Trip.objects.count(),
    ) == (6, 3, 5)
    assert Trip.objects.get(pk=1).route.name == "Тропа к лесному озеру"
    assert Route.objects.get(pk=1).trips.count() == 2


def test_orm_crud_and_protection():
    tourist = Tourist.objects.create(name="Тест", email="test@example.org")
    tourist.name = "Изменено"
    tourist.save()
    tourist.refresh_from_db()
    assert tourist.name == "Изменено"
    tourist.delete()
    with pytest.raises(ProtectedError):
        Route.objects.get(pk=1).delete()


def test_capacity_and_self_exclusion():
    trip = Trip.objects.get(pk=1)
    trip.full_clean()
    trip.people = 8
    with pytest.raises(ValidationError):
        trip.full_clean()
    assert 1 not in available_routes(date(2026, 11, 8), 4).values_list(
        "pk", flat=True
    )
    assert 1 in available_routes(date(2026, 11, 8), 3).values_list(
        "pk", flat=True
    )


def test_filters_sort_and_pagination():
    client = Client()
    response = client.get("/trips/?sort=people&page=1")
    assert len(response.context["trips"]) == 3
    assert "sort=people" in response.context["filter_query"]
    assert client.get("/trips/?date=bad").status_code == 400
    assert (
        client.get("/trips/?date=2026-11-08")
        .context["page_obj"]
        .paginator.count
        == 2
    )
