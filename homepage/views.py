from datetime import date
from django.db.models import Avg, Count, Q, Sum
from django.http import HttpResponseBadRequest
from django.shortcuts import render
from routes_web.models import Route
from trips_web.models import Tourist, Trip
from services import available_routes
from .forms import AvailabilityForm


def index(request):
    return render(
        request,
        "homepage/index.html",
        {
            "route_count": Route.objects.count(),
            "tourist_count": Tourist.objects.count(),
            "trip_count": Trip.objects.count(),
            "today": date.today(),
        },
    )


def tourist_list(request):
    return render(
        request, "homepage/tourists.html", {"tourists": Tourist.objects.all()}
    )


def availability(request):
    data = request.GET.copy()
    data.setdefault("date", date.today().isoformat())
    data.setdefault("people", "1")
    form = AvailabilityForm(data)
    valid = form.is_valid()
    routes = (
        available_routes(
            form.cleaned_data["date"], form.cleaned_data["people"]
        )
        if valid
        else Route.objects.none()
    )
    return render(
        request,
        "homepage/search.html",
        {"form": form, "routes": routes},
        status=200 if valid else 400,
    )


def statistics(request):
    try:
        minimum = int(request.GET.get("minimum", "2"))
        if minimum < 1:
            raise ValueError
    except ValueError:
        return HttpResponseBadRequest("Минимум должен быть положительным.")
    routes = Route.objects.annotate(
        trip_count=Count("trips", filter=Q(trips__status="active")),
        total_people=Sum(
            "trips__people", filter=Q(trips__status="active"), default=0
        ),
    )
    tourists = Tourist.objects.annotate(
        trip_count=Count("trips", filter=Q(trips__status="active"))
    )
    return render(
        request,
        "homepage/stats.html",
        {
            "total_routes": Route.objects.count(),
            "distance": Route.objects.filter(is_open=True).aggregate(
                total_km=Sum("distance_km", default=0),
                average_km=Avg("distance_km", default=0),
            ),
            "route_stats": routes,
            "tourist_stats": tourists,
            "popular": routes.filter(trip_count__gte=minimum),
            "minimum": minimum,
            "status_counts": Trip.objects.values("status")
            .annotate(total=Count("pk"))
            .order_by("status"),
        },
    )
