from django.http import HttpResponse

from services import get_state
from web_utils import page


def index(request):
    state = get_state()
    content = (
        '<p class="eyebrow">ЛИЧНЫЙ АТЛАС ПУТЕШЕСТВИЙ</p>'
        "<h1>Учёт маршрутов для туризма</h1>"
        "<p>Планируйте походы, выбирайте тропы и берегите впечатления.</p>"
        f'<p>Маршрутов: {len(state["routes"])}. '
        f'Туристов: {len(state["tourists"])}. '
        f'Походов: {len(state["trips"])}.</p>'
        '<a class="btn btn-success" href="/routes/">Все маршруты →</a>'
    )
    return HttpResponse(page("Главная", content))
