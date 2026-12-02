from django.db import migrations, models


def forward(apps, schema_editor):
    Trip = apps.get_model("trips_web", "Trip")
    Trip.objects.filter(is_cancelled=True).update(status="cancelled")
    Trip.objects.filter(is_cancelled=False).update(status="active")


def backward(apps, schema_editor):
    Trip = apps.get_model("trips_web", "Trip")
    Trip.objects.filter(status="cancelled").update(is_cancelled=True)
    Trip.objects.exclude(status="cancelled").update(is_cancelled=False)


class Migration(migrations.Migration):
    dependencies = [("trips_web", "0001_initial")]
    operations = [
        migrations.AddField(
            model_name="trip",
            name="status",
            field=models.CharField(
                "Статус",
                max_length=12,
                choices=[
                    ("active", "Активный"),
                    ("cancelled", "Отменён"),
                    ("completed", "Завершён"),
                ],
                default="active",
                db_index=True,
            ),
        ),
        migrations.RunPython(forward, backward),
        migrations.RemoveConstraint(
            model_name="trip", name="tourist_active_date"
        ),
        migrations.RemoveField(model_name="trip", name="is_cancelled"),
        migrations.AddConstraint(
            model_name="trip",
            constraint=models.UniqueConstraint(
                fields=("tourist", "date"),
                condition=models.Q(status="active"),
                name="tourist_active_status_date",
            ),
        ),
    ]
