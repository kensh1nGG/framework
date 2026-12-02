from datetime import timedelta
import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.utils import timezone
from blog.models import Category, Post


@pytest.fixture
def posts(db):
    user = get_user_model().objects.create_user("writer")
    category = Category.objects.create(title="Путешествия", slug="travel")
    visible = Post.objects.create(
        title="Опубликован", text="Маршрут", author=user, category=category
    )
    Post.objects.create(
        title="Черновик",
        text="Скрыто",
        author=user,
        category=category,
        is_published=False,
    )
    Post.objects.create(
        title="Будущее",
        text="Скрыто",
        author=user,
        category=category,
        pub_date=timezone.now() + timedelta(days=1),
    )
    return visible, category


def test_published_feed_and_detail(posts):
    post, category = posts
    client = Client()
    text = client.get("/").content.decode()
    assert (
        "Опубликован" in text
        and "Черновик" not in text
        and "Будущее" not in text
    )
    assert client.get(f"/posts/{post.pk}/").status_code == 200
    assert client.get(f"/posts/{post.pk+1}/").status_code == 404


def test_unpublished_category_hides_posts(posts):
    post, category = posts
    category.is_published = False
    category.save()
    assert Client().get("/category/travel/").status_code == 404
    assert Client().get(f"/posts/{post.pk}/").status_code == 404


def test_static_pages(posts):
    for url in ["/about/", "/rules/", "/category/travel/"]:
        assert Client().get(url).status_code == 200
