from django.urls import path

from . import views

app_name = "trips"
urlpatterns = [
    path("new/", views.trip_edit, name="create"),
    path("<int:trip_id>/edit/", views.trip_edit, name="edit"),
    path("<int:trip_id>/cancel/", views.trip_cancel, name="cancel"),
    path("", views.trip_list, name="list"),
    path("<int:trip_id>/", views.trip_detail, name="detail"),
]
