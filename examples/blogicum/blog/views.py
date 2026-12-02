from django.shortcuts import get_object_or_404, render
from .models import Category, Post


def index(request):
    return render(
        request,
        "blog/index.html",
        {"posts": Post.objects.published()[:5], "title": "Лента записей"},
    )


def detail(request, post_id):
    return render(
        request,
        "blog/detail.html",
        {"post": get_object_or_404(Post.objects.published(), pk=post_id)},
    )


def category(request, slug):
    category = get_object_or_404(Category, slug=slug, is_published=True)
    return render(
        request,
        "blog/index.html",
        {
            "posts": Post.objects.published().filter(category=category),
            "title": category.title,
        },
    )


def about(request):
    return render(
        request,
        "blog/info.html",
        {
            "title": "О проекте",
            "text": "Локальный Блогикум с ORM и публикациями.",
        },
    )


def rules(request):
    return render(
        request,
        "blog/info.html",
        {"title": "Правила", "text": "Уважайте других авторов и читателей."},
    )
