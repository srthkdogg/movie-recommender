from django.urls import path
from . import views


urlpatterns = [
    path("", views.movie_list, name="movie_list"),
    path("recommend/<int:movie_id>/", views.recommend_movies, name="recommend_movies"),
]