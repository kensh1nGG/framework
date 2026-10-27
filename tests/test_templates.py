"""Проверки шаблонной архитектуры ПР6."""

from pathlib import Path

from django.test import Client
from django.urls import reverse


def test_template_static_and_named_links():
    response = Client().get(reverse("routes:list"))
    text = response.content.decode()
    assert "/static/style.css" in text
    assert "/static/main.js" in text
    assert "/static/img/logo.svg" in text
    assert reverse("routes:detail", args=[1]) in text


def test_trip_status_and_related_route():
    text = Client().get(reverse("trips:detail", args=[4])).content.decode()
    assert "Отменён" in text
    assert reverse("routes:detail", args=[3]) in text


def test_views_do_not_generate_html():
    root = Path(__file__).resolve().parent.parent
    for app in ("homepage", "routes_web", "trips_web"):
        text = (root / app / "views.py").read_text(encoding="utf-8")
        assert "from web_utils import page" not in text
        assert "return render(" in text
