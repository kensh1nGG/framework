from datetime import date

from django.shortcuts import render

from services import get_state


def index(request):
    state = get_state()
    return render(
        request,
        "homepage/index.html",
        {
            "route_count": len(state["routes"]),
            "tourist_count": len(state["tourists"]),
            "trip_count": len(state["trips"]),
            "today": date.today(),
        },
    )
