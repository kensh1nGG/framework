from datetime import date

from django.http import HttpResponseBadRequest
from django.shortcuts import render

from db.database import fetch_all, fetch_one


def index(request):
    return render(
        request,
        "homepage/index.html",
        {
            "route_count": fetch_one("route_count")["total_routes"],
            "tourist_count": len(fetch_all("tourist_list")),
            "trip_count": len(fetch_all("trip_list")),
            "today": date.today(),
        },
    )


def tourist_list(request):
    return render(
        request,
        "homepage/tourists.html",
        {
            "tourists": fetch_all("tourist_list"),
        },
    )


def availability(request):
    selected_date = request.GET.get("date", date.today().isoformat())
    try:
        date.fromisoformat(selected_date)
        people = int(request.GET.get("people", "1"))
        if people <= 0:
            raise ValueError
    except ValueError:
        return HttpResponseBadRequest("Проверьте дату и размер группы.")
    return render(
        request,
        "homepage/search.html",
        {
            "routes": fetch_all("available_routes", (selected_date, people)),
            "selected_date": selected_date,
            "people": people,
        },
    )


def statistics(request):
    try:
        minimum = int(request.GET.get("minimum", "2"))
        if minimum <= 0:
            raise ValueError
    except ValueError:
        return HttpResponseBadRequest("Минимум должен быть положительным.")
    return render(
        request,
        "homepage/stats.html",
        {
            "total_routes": fetch_one("route_count")["total_routes"],
            "distance": fetch_one("total_distance"),
            "route_stats": fetch_all("trips_by_route"),
            "tourist_stats": fetch_all("trips_by_tourist"),
            "popular": fetch_all("popular_routes", (minimum,)),
            "minimum": minimum,
        },
    )
