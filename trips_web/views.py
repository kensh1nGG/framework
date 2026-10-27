from django.http import Http404
from django.shortcuts import render

from services import trip_cards


def trip_list(request):
    return render(request, "trips_web/list.html", {"trips": trip_cards()})


def trip_detail(request, trip_id):
    trip = next((row for row in trip_cards() if row["id"] == trip_id), None)
    if trip is None:
        raise Http404("Поход не найден.")
    return render(request, "trips_web/detail.html", {"trip": trip})
