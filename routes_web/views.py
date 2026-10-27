from math import isfinite

from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import render

from db.database import fetch_all, fetch_one


def route_list(request):
    max_distance = request.GET.get("max_distance", "")
    if max_distance:
        try:
            distance = float(max_distance)
            if not isfinite(distance) or distance <= 0:
                raise ValueError
        except ValueError:
            return HttpResponseBadRequest("Укажите положительную длину.")
        routes = fetch_all("routes_by_distance", (distance,))
    elif request.GET.get("open") == "1":
        routes = fetch_all("routes_by_status", (1,))
    else:
        routes = fetch_all("route_list")
    return render(
        request,
        "routes_web/list.html",
        {
            "routes": routes,
            "max_distance": max_distance,
        },
    )


def route_detail(request, route_id):
    route = fetch_one("route_detail", (route_id,))
    if route is None:
        raise Http404("Маршрут не найден.")
    return render(
        request,
        "routes_web/detail.html",
        {
            "route": route,
            "trips": fetch_all("route_trips", (route_id,)),
        },
    )
