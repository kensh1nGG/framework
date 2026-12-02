from django.urls import path
from django.contrib import admin
from blog import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.index, name="index"),
    path("posts/<int:post_id>/", views.detail, name="detail"),
    path("category/<slug:slug>/", views.category, name="category"),
    path("about/", views.about, name="about"),
    path("rules/", views.rules, name="rules"),
]
