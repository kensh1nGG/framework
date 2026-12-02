from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum


class Tourist(models.Model):
    name = models.CharField("Имя", max_length=160)
    email = models.EmailField("Электронная почта", unique=True)

    class Meta:
        verbose_name = "Турист"
        verbose_name_plural = "Туристы"
        ordering = ["name", "pk"]

    def __str__(self):
        return self.name


class Trip(models.Model):
    route = models.ForeignKey(
        "routes_web.Route",
        verbose_name="Маршрут",
        on_delete=models.PROTECT,
        related_name="trips",
    )
    tourist = models.ForeignKey(
        Tourist,
        verbose_name="Организатор",
        on_delete=models.PROTECT,
        related_name="trips",
    )
    date = models.DateField("Дата выхода", db_index=True)
    people = models.PositiveIntegerField(
        "Человек", validators=[MinValueValidator(1)]
    )
    is_cancelled = models.BooleanField("Отменён", default=False)

    class Meta:
        verbose_name = "Поход"
        verbose_name_plural = "Походы"
        ordering = ["-date", "-pk"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(people__gt=0), name="trip_positive_people"
            ),
            models.UniqueConstraint(
                fields=["tourist", "date"],
                condition=models.Q(is_cancelled=False),
                name="tourist_active_date",
            ),
        ]

    def __str__(self):
        return f"{self.route} — {self.date}"

    @property
    def route_name(self):
        return self.route.name

    @property
    def tourist_name(self):
        return self.tourist.name

    def clean(self):
        super().clean()
        if (
            self.is_cancelled
            or not self.route_id
            or not self.tourist_id
            or not self.date
        ):
            return
        if not self.route.is_open:
            raise ValidationError({"route": "Маршрут временно закрыт."})
        others = Trip.objects.filter(is_cancelled=False).exclude(pk=self.pk)
        if others.filter(tourist_id=self.tourist_id, date=self.date).exists():
            raise ValidationError(
                {"date": "У организатора уже есть активный поход на эту дату."}
            )
        used = (
            others.filter(route_id=self.route_id, date=self.date).aggregate(
                total=Sum("people")
            )["total"]
            or 0
        )
        if self.people and used + self.people > self.route.max_people:
            raise ValidationError({"people": "Недостаточно мест для группы."})
