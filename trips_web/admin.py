from django.contrib import admin
from .models import Tourist, Trip


class TripInline(admin.TabularInline):
    model = Trip
    extra = 0
    fields = ("route", "tourist", "date", "people", "status")
    autocomplete_fields = ("route", "tourist")
    show_change_link = True


@admin.register(Tourist)
class TouristAdmin(admin.ModelAdmin):
    list_display = ("name", "email")
    search_fields = ("name", "email")
    ordering = ("name",)
    inlines = (TripInline,)


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ("id", "route", "tourist", "date", "people", "status")
    list_filter = ("status", "date", "route__region")
    search_fields = ("route__name", "tourist__name", "tourist__email")
    list_select_related = ("route", "tourist")
    ordering = ("-date", "-pk")
    date_hierarchy = "date"
    autocomplete_fields = ("route", "tourist")
    list_per_page = 20


admin.site.site_header = "Тропа — управление маршрутами"
admin.site.site_title = "Тропа"
admin.site.index_title = "Маршруты, туристы и походы"
