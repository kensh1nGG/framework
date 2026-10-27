"""Проверка HTTP-слоя без Django ORM и без базы Django."""

import os

import django
import pytest
from django.test import Client

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()


@pytest.fixture
def client():
    return Client()


@pytest.mark.parametrize(
    "url", ["/", "/routes/", "/routes/1/", "/trips/", "/trips/1/"]
)
def test_pages(client, url):
    response = client.get(url)
    assert response.status_code == 200
    assert "Тропа" in response.content.decode()


def test_unknown_objects_and_url(client):
    for url in ["/routes/99999/", "/trips/99999/", "/unknown/"]:
        assert client.get(url).status_code == 404


def test_empty_route_list(client):
    from db.database import connect

    with connect() as connection:
        with connection:
            connection.execute("DELETE FROM routes")
    response = client.get("/routes/")
    assert "Маршрутов пока нет" in response.content.decode()
