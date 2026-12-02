from django import forms
from trips_web.forms import BootstrapMixin


class AvailabilityForm(BootstrapMixin, forms.Form):
    date = forms.DateField(
        label="Дата выхода", widget=forms.DateInput(attrs={"type": "date"})
    )
    people = forms.IntegerField(
        label="Человек в группе", min_value=1, max_value=100000
    )
