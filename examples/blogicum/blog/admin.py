from django.contrib import admin
from .models import Category, Location, Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "pub_date", "is_published")
    search_fields = ("title", "text", "author__username")
    list_filter = ("is_published", "category", "pub_date")
    list_select_related = ("author", "category")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("title",)}
    list_display = ("title", "slug", "is_published")


admin.site.register(Location)
