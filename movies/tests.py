from django.urls import reverse
from django.test import TestCase

from .models import Movie
from .recommender import build_movie_dataframe, get_content_based_recommendations
from .views import MOVIES_PER_HOME_PAGE, group_movies_by_first_letter


class RecommenderTests(TestCase):
    def setUp(self):
        self.interstellar = Movie.objects.create(
            title="Interstellar",
            genre="Sci-Fi",
            release_year=2014,
            description="Astronauts travel through space to find a new home.",
        )
        self.martian = Movie.objects.create(
            title="The Martian",
            genre="Sci-Fi",
            release_year=2015,
            description="An astronaut is stranded on Mars and survives using science.",
        )
        self.titanic = Movie.objects.create(
            title="Titanic",
            genre="Romance",
            release_year=1997,
            description="A love story during a tragic ship sinking.",
        )

    def test_build_movie_dataframe_combines_movie_text(self):
        df = build_movie_dataframe()

        self.assertEqual(len(df), 3)
        self.assertIn("content", df.columns)
        self.assertIn("Sci-Fi", df.loc[df["title"] == "Interstellar", "content"].iloc[0])

    def test_content_based_recommender_returns_similar_movies(self):
        recommendations = get_content_based_recommendations(self.interstellar, limit=2)

        self.assertEqual(recommendations[0], self.martian)
        self.assertTrue(hasattr(recommendations[0], "similarity_score"))
        self.assertNotIn(self.interstellar, recommendations)


class HomePageTests(TestCase):
    def setUp(self):
        self.aliens = Movie.objects.create(
            title="Aliens",
            genre="Sci-Fi",
            release_year=1986,
            description="Space marines encounter dangerous creatures.",
        )
        self.anatomy = Movie.objects.create(
            title="Anatomy of a Murder",
            genre="Drama",
            release_year=1959,
            description="A courtroom drama about a murder case.",
        )
        self.batman = Movie.objects.create(
            title="Batman",
            genre="Action",
            release_year=1989,
            description="A masked hero protects Gotham.",
        )

    def test_group_movies_by_first_letter(self):
        groups = group_movies_by_first_letter([self.aliens, self.anatomy, self.batman])

        self.assertEqual(groups[0][0], "A")
        self.assertEqual(groups[0][1], [self.aliens, self.anatomy])
        self.assertEqual(groups[1][0], "B")
        self.assertEqual(groups[1][1], [self.batman])

    def test_home_page_lists_movies_with_recommendation_links(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A")
        self.assertContains(response, "Aliens")
        self.assertContains(response, reverse("recommend_movies", args=[self.aliens.id]))

    def test_home_page_uses_pagination_for_all_movies(self):
        movies_to_create = []
        for index in range(MOVIES_PER_HOME_PAGE):
            movies_to_create.append(
                Movie(
                    title=f"Extra Movie {index:03}",
                    genre="Drama",
                    release_year=2000,
                    description="A test movie.",
                )
            )
        Movie.objects.bulk_create(movies_to_create)

        first_page = self.client.get(reverse("home"))
        second_page = self.client.get(reverse("home"), {"page": 2})

        self.assertContains(first_page, "Next page")
        self.assertContains(second_page, "Previous page")
        self.assertContains(second_page, "Page 2")


class MovieListSearchTests(TestCase):
    def setUp(self):
        self.matrix = Movie.objects.create(
            title="The Matrix",
            genre="Sci-Fi",
            release_year=1999,
            description="A hacker discovers a simulated world.",
        )
        self.memento = Movie.objects.create(
            title="Memento",
            genre="Thriller",
            release_year=2000,
            description="A man searches for answers with short-term memory loss.",
        )

    def test_movie_list_searches_database_titles(self):
        response = self.client.get(reverse("movie_list"), {"q": "matrix"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The Matrix")
        self.assertContains(response, "Showing movies from your database")
        self.assertNotContains(response, "Memento")

    def test_movie_list_empty_search_shows_default_movies(self):
        response = self.client.get(reverse("movie_list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The Matrix")
        self.assertContains(response, "Memento")
