from django.urls import include, path

urlpatterns = [
    path("", include("homepage.urls")),
    path("routes/", include("routes_web.urls")),
    path("trips/", include("trips_web.urls")),
]
