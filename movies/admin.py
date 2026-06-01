from django.contrib import admin
from .models import Movie


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "release_year", "genre", "average_rating", "rating_count")
    search_fields = ("title", "genre", "ml_movie_id")
    list_filter = ("release_year", "genre")
