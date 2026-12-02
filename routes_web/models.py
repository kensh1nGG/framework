from django.core.validators import MinValueValidator
from django.db import models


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
