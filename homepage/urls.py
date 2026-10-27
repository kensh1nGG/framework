from django.urls import path

from . import views

app_name = "homepage"
urlpatterns = [
    path("", views.index, name="index"),
    path("tourists/", views.tourist_list, name="tourists"),
    path("search/", views.availability, name="search"),
    path("stats/", views.statistics, name="stats"),
]
