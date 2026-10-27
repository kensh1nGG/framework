from html import escape

from django.http import Http404, HttpResponse

from services import get_route, get_state
from web_utils import page


def route_list(request):
    cards = []
    for route in get_state()["routes"]:
        cards.append(
            '<article class="route-card">'
            f'<p class="eyebrow">{escape(route.region)}</p>'
            f'<h2><a href="/routes/{route.id}/">'
            f"{escape(route.name)}</a></h2>"
            f"<p>{route.distance_km:g} км · "
            f"До {route.max_people} человек</p></article>"
        )
    content = "<h1>Маршруты</h1>" + (
        '<div class="route-grid">' + "".join(cards) + "</div>"
        if cards
        else "<p>Маршрутов пока нет.</p>"
    )
    return HttpResponse(page("Маршруты", content))


def route_detail(request, route_id):
    try:
        route = get_route(route_id)
    except ValueError as error:
        raise Http404("Маршрут не найден.") from error
    status = "Доступен" if route.is_open else "Временно закрыт"
    content = (
        f'<p class="eyebrow">{escape(route.region)}</p>'
        f"<h1>{escape(route.name)}</h1>"
        f"<p>{route.distance_km:g} км · {escape(route.difficulty)}</p>"
        f"<p>{escape(route.description)}</p><p>{status}</p>"
        '<a href="/routes/">← Все маршруты</a>'
    )
    return HttpResponse(page(route.name, content))
