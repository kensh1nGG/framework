from django.http import Http404
from django.shortcuts import render

from services import get_route, get_state, trip_cards


def route_list(request):
    return render(
        request,
        "routes_web/list.html",
        {
            "routes": get_state()["routes"],
        },
    )


def route_detail(request, route_id):
    try:
        route = get_route(route_id)
    except ValueError as error:
        raise Http404("Маршрут не найден.") from error
    trips = [row for row in trip_cards() if row["route_id"] == route_id]
    return render(
        request,
        "routes_web/detail.html",
        {
            "route": route,
            "trips": trips,
        },
    )
