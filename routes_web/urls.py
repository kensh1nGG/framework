from django.urls import path

from . import views

app_name = "routes"
urlpatterns = [
    path("new/", views.route_edit, name="create"),
    path("<int:route_id>/edit/", views.route_edit, name="edit"),
    path("by-slug/<slug:slug>/", views.route_detail, name="by_slug"),
    path("", views.route_list, name="list"),
    path("<int:route_id>/", views.route_detail, name="detail"),
]
