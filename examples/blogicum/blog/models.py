from django.conf import settings
from django.db import models
from django.utils import timezone


class PublishedModel(models.Model):
    is_published = models.BooleanField("Опубликовано", default=True)
    created_at = models.DateTimeField("Создано", auto_now_add=True)

    class Meta:
        abstract = True


class Category(PublishedModel):
    title = models.CharField("Название", max_length=120)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.title


class Location(PublishedModel):
    name = models.CharField(max_length=120)

    def __str__(self):
        return self.name


class PostQuerySet(models.QuerySet):
    def published(self):
        return self.filter(
            is_published=True,
            category__is_published=True,
            pub_date__lte=timezone.now(),
        ).select_related("author", "category", "location")


class Post(PublishedModel):
    title = models.CharField("Заголовок", max_length=160)
    text = models.TextField("Текст")
    pub_date = models.DateTimeField("Дата публикации", default=timezone.now)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, related_name="posts"
    )
    location = models.ForeignKey(
        Location, on_delete=models.SET_NULL, null=True, blank=True
    )
    objects = PostQuerySet.as_manager()

    class Meta:
        ordering = ("-pub_date", "-pk")

    def __str__(self):
        return self.title
