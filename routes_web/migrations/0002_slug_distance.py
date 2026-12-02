from django.db import migrations, models
from django.db.models.functions import Cast


def fill_slugs(apps, schema_editor):
    Route = apps.get_model("routes_web", "Route")
    for route in Route.objects.all():
        route.slug = f"route-{route.pk}"
        route.save(update_fields=["slug"])


class Migration(migrations.Migration):
    dependencies = [("routes_web", "0001_initial")]
    operations = [
        migrations.AddField(
            model_name="route",
            name="slug",
            field=models.SlugField(
                "Адрес страницы", max_length=180, null=True, blank=True
            ),
        ),
        migrations.RunPython(fill_slugs, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="route",
            name="slug",
            field=models.SlugField(
                "Адрес страницы", max_length=180, unique=True, blank=True
            ),
        ),
        migrations.AddField(
            model_name="route",
            name="distance_m",
            field=models.GeneratedField(
                expression=Cast(
                    models.F("distance_km") * 1000,
                    output_field=models.IntegerField(),
                ),
                output_field=models.IntegerField(),
                db_persist=True,
                verbose_name="Длина в метрах",
            ),
        ),
    ]
