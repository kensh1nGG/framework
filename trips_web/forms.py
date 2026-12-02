from django import forms
from django.utils import timezone
from routes_web.models import Route
from .models import Tourist, Trip


class BootstrapMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = (
                "form-check-input"
                if isinstance(field.widget, forms.CheckboxInput)
                else "form-control"
            )


class TripFilterForm(BootstrapMixin, forms.Form):
    q = forms.CharField(label="Поиск", required=False, max_length=160)
    route = forms.ModelChoiceField(
        label="Маршрут",
        queryset=Route.objects.all(),
        required=False,
        empty_label="Все маршруты",
    )
    tourist = forms.ModelChoiceField(
        label="Организатор",
        queryset=Tourist.objects.all(),
        required=False,
        empty_label="Все туристы",
    )
    date = forms.DateField(
        label="Дата выхода",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    status = forms.ChoiceField(
        label="Статус",
        required=False,
        choices=[("", "Все статусы")] + list(Trip.Status.choices),
    )
    sort = forms.ChoiceField(
        label="Сортировка",
        required=False,
        choices=[
            ("-date", "Сначала новые"),
            ("date", "Сначала ранние"),
            ("people", "По размеру группы"),
            ("-people", "Большие группы"),
            ("route__name", "По маршруту"),
            ("tourist__name", "По организатору"),
        ],
    )


class TripForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Trip
        fields = ("route", "tourist", "date", "people")
        widgets = {
            "date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})
        }
        help_texts = {"people": "Учитываются все активные группы на дату."}

    def clean_date(self):
        day = self.cleaned_data["date"]
        if day < timezone.localdate():
            raise forms.ValidationError("Дата похода не может быть в прошлом.")
        return day
