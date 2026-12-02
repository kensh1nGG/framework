from django.contrib import admin
from .models import Route
from trips_web.admin import TripInline


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ("name", "region", "distance_km", "max_people", "is_open")
    list_filter = ("is_open", "difficulty", "region")
    search_fields = ("name", "region", "description")
    ordering = ("name",)
    readonly_fields = ("distance_m",)
    prepopulated_fields = {"slug": ("name",)}
    inlines = (TripInline,)
