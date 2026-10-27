from html import escape

from django.http import Http404, HttpResponse

from services import trip_cards
from web_utils import page


def trip_list(request):
    rows = []
    for trip in trip_cards():
        status = "Отменён" if trip["is_cancelled"] else "Активен"
        rows.append(
            f'<li><a href="/trips/{trip["id"]}/">'
            f'{escape(trip["route_name"])}</a> · '
            f'{escape(trip["tourist_name"])} · {trip["date"]} · {status}</li>'
        )
    content = "<h1>Походы</h1><ul>" + "".join(rows) + "</ul>"
    return HttpResponse(page("Походы", content))


def trip_detail(request, trip_id):
    trip = next((row for row in trip_cards() if row["id"] == trip_id), None)
    if trip is None:
        raise Http404("Поход не найден.")
    content = (
        f'<h1>Поход #{trip["id"]}</h1>'
        f'<p>Маршрут: {escape(trip["route_name"])}</p>'
        f'<p>Организатор группы: {escape(trip["tourist_name"])}</p>'
        f'<p>{trip["date"]}, {trip["people"]} человек</p>'
        f'<a href="/routes/{trip["route_id"]}/">Открыть маршрут</a>'
    )
    return HttpResponse(page("Поход", content))
