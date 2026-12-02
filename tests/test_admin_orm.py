from datetime import date
from django.contrib.auth import get_user_model
from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext
from routes_web.models import Route
from trips_web.models import Trip
from services import available_routes


def test_status_manager_and_completed_capacity():
    trip = Trip.objects.get(pk=1)
    trip.status = Trip.Status.COMPLETED
    trip.save()
    assert Trip.objects.active().count() == 3
    assert Trip.objects.cancelled().count() == 1
    assert Trip.objects.completed().count() == 1
    assert 1 in available_routes(date(2026, 11, 8), 7).values_list(
        "pk", flat=True
    )
    assert Trip.objects.search("озеру").count() == 2


def test_slug_generated_and_select_related():
    route = Route.objects.get(pk=1)
    assert route.distance_m == 12500
    assert Client().get(route.get_absolute_url()).status_code == 200
    with CaptureQueriesContext(connection) as queries:
        list(
            (trip.route.name, trip.tourist.name)
            for trip in Trip.objects.with_details()
        )
    assert len(queries) == 1


def test_admin_search_filter_and_access():
    client = Client()
    assert client.get("/admin/").status_code == 302
    user = get_user_model().objects.create_superuser(
        "test_admin", "a@example.org", "test-password-local"
    )
    client.force_login(user)
    for url in [
        "/admin/",
        "/admin/routes_web/route/",
        "/admin/trips_web/tourist/",
        "/admin/trips_web/trip/?status__exact=cancelled",
        "/admin/trips_web/trip/?q=озеру",
        "/admin/routes_web/route/1/change/",
    ]:
        assert client.get(url).status_code == 200
