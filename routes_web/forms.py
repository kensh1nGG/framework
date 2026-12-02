from django import forms
from .models import Route
from trips_web.forms import BootstrapMixin


class RouteForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Route
        fields = (
            "name",
            "region",
            "distance_km",
            "max_people",
            "difficulty",
            "is_open",
            "description",
            "image",
        )
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if len(name) < 3:
            raise forms.ValidationError(
                "Название должно содержать не менее трёх символов."
            )
        return name

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if image and image.size > 5 * 1024 * 1024:
            raise forms.ValidationError(
                "Максимальный размер изображения — 5 МБ."
            )
        return image
