from django.core.validators import MinValueValidator
from django.db import models
from django.db.models.functions import Cast
from django.urls import reverse
from django.utils.text import slugify
from uuid import uuid4
from django.core.exceptions import ValidationError


class Route(models.Model):
    name = models.CharField("Название", max_length=160)
    region = models.CharField("Регион", max_length=120)
    distance_km = models.FloatField(
        "Длина в км", validators=[MinValueValidator(0.1)]
    )
    max_people = models.PositiveIntegerField(
        "Мест на дату", validators=[MinValueValidator(1)]
    )
    difficulty = models.CharField("Сложность", max_length=30)
    is_open = models.BooleanField("Открыт", default=True)
    description = models.TextField("Описание", blank=True)

    image = models.ImageField(
        "Изображение", upload_to="routes/%Y/%m/", blank=True
    )

    slug = models.SlugField(
        "Адрес страницы", max_length=180, unique=True, blank=True
    )
    distance_m = models.GeneratedField(
        expression=Cast(
            models.F("distance_km") * 1000, output_field=models.IntegerField()
        ),
        output_field=models.IntegerField(),
        db_persist=True,
        verbose_name="Длина в метрах",
    )

    def get_absolute_url(self):
        return reverse("routes:by_slug", kwargs={"slug": self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = (slugify(self.name) or "route") + "-" + uuid4().hex[:8]
        super().save(*args, **kwargs)

    def clean(self):
        super().clean()
        if self.pk and self.max_people:
            totals = (
                self.trips.filter(status="active")
                .values("date")
                .annotate(total=models.Sum("people"))
            )
            if totals.filter(total__gt=self.max_people).exists():
                raise ValidationError(
                    {"max_people": "Лимит меньше текущей записи групп."}
                )

    class Meta:
        verbose_name = "Маршрут"
        verbose_name_plural = "Маршруты"
        ordering = ["name", "pk"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(distance_km__gt=0),
                name="route_positive_distance",
            ),
            models.CheckConstraint(
                condition=models.Q(max_people__gt=0),
                name="route_positive_capacity",
            ),
        ]

    def __str__(self):
        return self.name
