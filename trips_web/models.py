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


class TripQuerySet(models.QuerySet):
    def active(self):
        return self.filter(status="active")

    def cancelled(self):
        return self.filter(status="cancelled")

    def completed(self):
        return self.filter(status="completed")

    def on_date(self, day):
        return self.filter(date=day)

    def with_details(self):
        return self.select_related("route", "tourist")

    def search(self, text):
        return self.filter(
            models.Q(route__name__icontains=text)
            | models.Q(tourist__name__icontains=text)
        )


class Trip(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Активный"
        CANCELLED = "cancelled", "Отменён"
        COMPLETED = "completed", "Завершён"

    objects = TripQuerySet.as_manager()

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
    status = models.CharField(
        "Статус",
        max_length=12,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
    )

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
                condition=models.Q(status="active"),
                name="tourist_active_status_date",
            ),
        ]

    def __str__(self):
        return f"{self.route} — {self.date}"

    @property
    def is_cancelled(self):
        return self.status == self.Status.CANCELLED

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
        others = Trip.objects.active().exclude(pk=self.pk)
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
