from math import isfinite
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, render
from .models import Route
from .forms import RouteForm
from django.shortcuts import redirect
from django.contrib import messages


def route_list(request):
    routes = Route.objects.all()
    maximum = request.GET.get("max_distance", "")
    if maximum:
        try:
            distance = float(maximum)
            if not isfinite(distance) or distance <= 0:
                raise ValueError
        except ValueError:
            return HttpResponseBadRequest("Укажите положительную длину.")
        routes = routes.filter(distance_km__lte=distance)
    if request.GET.get("open") == "1":
        routes = routes.filter(is_open=True)
    return render(
        request,
        "routes_web/list.html",
        {"routes": routes, "max_distance": maximum},
    )


def route_detail(request, route_id=None, slug=None):
    route = get_object_or_404(
        Route, **({"pk": route_id} if route_id else {"slug": slug})
    )
    return render(
        request,
        "routes_web/detail.html",
        {
            "route": route,
            "trips": route.trips.select_related("tourist", "route"),
        },
    )


def route_edit(request, route_id=None):
    route = get_object_or_404(Route, pk=route_id) if route_id else Route()
    form = RouteForm(
        request.POST if request.method == "POST" else None,
        request.FILES if request.method == "POST" else None,
        instance=route,
    )
    if request.method == "POST" and form.is_valid():
        route = form.save()
        messages.success(request, "Маршрут сохранён.")
        return redirect(route.get_absolute_url())
    return render(
        request, "routes_web/form.html", {"form": form, "route": route}
    )
