from django.shortcuts import render, get_object_or_404
from .models import Movie
from .recommender import get_content_based_recommendations


def home(request):
    return render(request, "movies/home.html")


def movie_list(request):
    movies = Movie.objects.all().order_by("title")[:100]

    return render(request, "movies/movie_list.html", {
        "movies": movies

    })


def recommend_movies(request, movie_id):
    selected_movie = get_object_or_404(Movie, id=movie_id)

    recommended_movies = get_content_based_recommendations(selected_movie)

    return render(request, "movies/recommendations.html", {
        "selected_movie": selected_movie,
        "recommended_movies": recommended_movies
    })
