"""Проверки реальных POST-сценариев, изображений и серверных ограничений."""

from datetime import timedelta
from io import BytesIO
import pytest
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.utils import timezone
from routes_web.forms import RouteForm
from routes_web.models import Route
from trips_web.forms import TripForm
from trips_web.models import Trip


def payload(**changes):
    values = {
        "route": 1,
        "tourist": 3,
        "date": (timezone.localdate() + timedelta(days=30)).isoformat(),
        "people": 2,
    }
    values.update(changes)
    return values


def test_create_redirect_and_edit_excludes_self():
    client = Client()
    count = Trip.objects.count()
    response = client.post("/trips/new/", payload())
    assert response.status_code == 302
    trip = Trip.objects.latest("pk")
    assert Trip.objects.count() == count + 1
    assert trip.status == Trip.Status.ACTIVE
    response = client.post(f"/trips/{trip.pk}/edit/", payload(people=12))
    assert response.status_code == 302
    trip.refresh_from_db()
    assert trip.people == 12


@pytest.mark.parametrize(
    "changes",
    [
        {"date": "2000-01-01"},
        {"people": 0},
        {"people": 13},
        {"date": "bad"},
        {"route": 999},
        {"route": 4},
        {"tourist": ""},
    ],
)
def test_invalid_form_does_not_save(changes):
    count = Trip.objects.count()
    response = Client().post("/trips/new/", payload(**changes))
    assert response.status_code == 200
    assert response.context["form"].errors
    assert Trip.objects.count() == count


def test_group_capacity_conflict_and_cancel():
    day = payload()["date"]
    Trip.objects.create(route_id=1, tourist_id=1, date=day, people=10)
    form = TripForm(payload(people=3))
    assert not form.is_valid() and "people" in form.errors
    client = Client()
    trip = Trip.objects.get(tourist_id=1, date=day)
    assert client.get(f"/trips/{trip.pk}/cancel/").status_code == 405
    trip.refresh_from_db()
    assert trip.status == Trip.Status.ACTIVE
    assert client.post(f"/trips/{trip.pk}/cancel/").status_code == 302
    trip.refresh_from_db()
    assert trip.status == Trip.Status.CANCELLED
    assert TripForm(payload(people=12)).is_valid()


def test_organizer_conflict_and_completed_ignored():
    day = payload()["date"]
    trip = Trip.objects.create(route_id=2, tourist_id=3, date=day, people=2)
    form = TripForm(payload())
    assert not form.is_valid() and "date" in form.errors
    trip.status = Trip.Status.COMPLETED
    trip.save()
    assert TripForm(payload()).is_valid()
    assert Client().post(f"/trips/{trip.pk}/cancel/").status_code == 400


def test_csrf_required_for_create_edit_and_cancel():
    client = Client(enforce_csrf_checks=True)
    for url in [
        "/trips/new/",
        "/trips/1/edit/",
        "/trips/1/cancel/",
        "/routes/1/edit/",
    ]:
        assert client.post(url, payload()).status_code == 403


def test_form_filter_errors_and_missing_objects():
    client = Client()
    assert client.get("/trips/?tourist=999").status_code == 400
    assert client.get("/trips/?status=completed").status_code == 200
    assert client.get("/trips/?date=bad").context["form"].errors
    for url in ["/trips/999/edit/", "/routes/999/edit/"]:
        assert client.get(url).status_code == 404
    assert client.post("/trips/999/cancel/").status_code == 404


def test_image_upload_display_and_invalid_file(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path
    image = BytesIO()
    Image.new("RGB", (60, 40), (30, 90, 60)).save(image, format="PNG")
    route = Route.objects.get(pk=1)
    values = {
        field: getattr(route, field)
        for field in (
            "name",
            "region",
            "distance_km",
            "max_people",
            "difficulty",
            "is_open",
            "description",
        )
    }
    values["image"] = SimpleUploadedFile(
        "forest.png", image.getvalue(), content_type="image/png"
    )
    response = Client().post("/routes/1/edit/", values)
    assert response.status_code == 302
    route.refresh_from_db()
    assert route.image.storage.exists(route.image.name)
    assert route.image.url in Client().get("/routes/1/").content.decode()
    bad = SimpleUploadedFile(
        "bad.png", b"not an image", content_type="image/png"
    )
    form = RouteForm(values, {"image": bad}, instance=route)
    assert not form.is_valid() and "image" in form.errors


def test_cannot_reduce_capacity_below_existing_groups():
    route = Route.objects.get(pk=1)
    form = RouteForm(
        {
            "name": route.name,
            "region": route.region,
            "distance_km": 12.5,
            "max_people": 8,
            "difficulty": route.difficulty,
            "is_open": True,
            "description": route.description,
        },
        instance=route,
    )
    assert not form.is_valid() and "max_people" in form.errors
