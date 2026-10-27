from django.http import Http404
from django.shortcuts import render

from db.database import fetch_all, fetch_one


def trip_list(request):
    return render(
        request,
        "trips_web/list.html",
        {
            "trips": fetch_all("trip_list"),
        },
    )


def trip_detail(request, trip_id):
    trip = fetch_one("trip_detail", (trip_id,))
    if trip is None:
        raise Http404("Поход не найден.")
    return render(request, "trips_web/detail.html", {"trip": trip})
