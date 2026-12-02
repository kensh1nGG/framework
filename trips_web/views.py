from datetime import date
from django.core.paginator import Paginator
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, render
from routes_web.models import Route
from .models import Trip


def trip_list(request):
    trips = Trip.objects.with_details()
    try:
        if request.GET.get("route"):
            trips = trips.filter(route_id=int(request.GET["route"]))
        if request.GET.get("date"):
            trips = trips.filter(date=date.fromisoformat(request.GET["date"]))
        if request.GET.get("cancelled") in ("0", "1"):
            trips = trips.filter(
                status=(
                    "cancelled"
                    if request.GET["cancelled"] == "1"
                    else "active"
                )
            )
    except (ValueError, TypeError):
        return HttpResponseBadRequest("Проверьте параметры фильтра.")
    if request.GET.get("q"):
        trips = trips.search(request.GET["q"])
    status = request.GET.get("status")
    if status in Trip.Status.values:
        trips = trips.filter(status=status)
    sort = request.GET.get("sort", "-date")
    if sort not in (
        "date",
        "-date",
        "route__name",
        "tourist__name",
        "people",
        "-people",
    ):
        sort = "-date"
    page = Paginator(trips.order_by(sort, "pk"), 3).get_page(
        request.GET.get("page")
    )
    params = request.GET.copy()
    params.pop("page", None)
    return render(
        request,
        "trips_web/list.html",
        {
            "trips": page,
            "page_obj": page,
            "filter_query": params.urlencode(),
            "routes": Route.objects.all(),
            "filters": request.GET,
            "sort": sort,
        },
    )


def trip_detail(request, trip_id):
    trip = get_object_or_404(Trip.objects.with_details(), pk=trip_id)
    return render(request, "trips_web/detail.html", {"trip": trip})
