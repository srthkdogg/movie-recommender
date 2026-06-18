from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models.functions import Lower

from .models import Movie
from .recommender import get_content_based_recommendations

MOVIES_PER_HOME_PAGE = 500


def home(request):
    all_movies = Movie.objects.all().order_by(Lower("title"))
    paginator = Paginator(all_movies, MOVIES_PER_HOME_PAGE)
    page_obj = paginator.get_page(request.GET.get("page"))
    movies = list(page_obj.object_list)
    movie_groups = group_movies_by_first_letter(movies)

    return render(request, "movies/home.html", {
        "movie_groups": movie_groups,
        "page_obj": page_obj,
        "movie_count": paginator.count,
        "page_start": page_obj.start_index() if paginator.count else 0,
        "page_end": page_obj.end_index() if paginator.count else 0,
    })


def group_movies_by_first_letter(movies):
    grouped_movies = []
    current_letter = None
    current_movies = []

    for movie in movies:
        first_character = movie.title[:1].upper()
        letter = first_character if first_character.isalpha() else "#"

        if letter != current_letter:
            if current_movies:
                grouped_movies.append((current_letter, current_movies))
            current_letter = letter
            current_movies = []

        current_movies.append(movie)

    if current_movies:
        grouped_movies.append((current_letter, current_movies))

    return grouped_movies


def movie_list(request):
    search_query = request.GET.get("q", "").strip()
    all_movies = Movie.objects.all().order_by(Lower("title"))

    if search_query:
        movies = all_movies.filter(title__icontains=search_query)
    else:
        movies = all_movies[:100]

    return render(request, "movies/movie_list.html", {
        "movies": movies,
        "search_query": search_query,
        "is_searching": bool(search_query),
    })


def recommend_movies(request, movie_id):
    selected_movie = get_object_or_404(Movie, id=movie_id)

    recommended_movies = get_content_based_recommendations(selected_movie)

    return render(request, "movies/recommendations.html", {
        "selected_movie": selected_movie,
        "recommended_movies": recommended_movies
    })
