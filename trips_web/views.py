from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render
from .models import Trip
from .forms import TripFilterForm, TripForm
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import redirect
from django.views.decorators.http import require_POST
from routes_web.models import Route


def trip_list(request):
    data = request.GET.copy()
    if "cancelled" in data and not data.get("status"):
        data["status"] = "cancelled" if data["cancelled"] == "1" else "active"
    data.setdefault("sort", "-date")
    form = TripFilterForm(data)
    trips = Trip.objects.with_details()
    valid = form.is_valid()
    if valid:
        values = form.cleaned_data
        if values["q"]:
            trips = trips.search(values["q"])
        for field in ("route", "tourist", "date", "status"):
            if values[field]:
                trips = trips.filter(**{field: values[field]})
        sort = values["sort"] or "-date"
        trips = trips.order_by(sort, "pk")
    else:
        trips = trips.none()
    page = Paginator(trips, 3).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(
        request,
        "trips_web/list.html",
        {
            "form": form,
            "trips": page,
            "page_obj": page,
            "filter_query": params.urlencode(),
        },
        status=200 if valid else 400,
    )


def trip_detail(request, trip_id):
    trip = get_object_or_404(Trip.objects.with_details(), pk=trip_id)
    return render(request, "trips_web/detail.html", {"trip": trip})


def trip_edit(request, trip_id=None):
    trip = get_object_or_404(Trip, pk=trip_id) if trip_id else Trip()
    if trip.pk and trip.status != Trip.Status.ACTIVE:
        return render(
            request, "trips_web/readonly.html", {"trip": trip}, status=400
        )
    form = TripForm(
        request.POST if request.method == "POST" else None, instance=trip
    )
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                # SQLite does not provide row-level locking.
                Route.objects.select_for_update().get(
                    pk=form.cleaned_data["route"].pk
                )
                candidate = form.save(commit=False)
                candidate.full_clean()
                candidate.save()
        except ValidationError as exc:
            form.add_error(None, exc)
        except IntegrityError:
            form.add_error(
                None, "Данные изменились: проверьте дату и повторите ввод."
            )
        else:
            messages.success(request, "Поход сохранён.")
            return redirect("trips:detail", trip_id=trip.pk)
    return render(request, "trips_web/form.html", {"form": form, "trip": trip})


@require_POST
def trip_cancel(request, trip_id):
    trip = get_object_or_404(Trip, pk=trip_id)
    if trip.status == Trip.Status.COMPLETED:
        return render(
            request, "trips_web/readonly.html", {"trip": trip}, status=400
        )
    trip.status = Trip.Status.CANCELLED
    trip.save(update_fields=["status"])
    messages.success(request, "Поход отменён. Места снова доступны.")
    return redirect("trips:detail", trip_id=trip.pk)
