from django.test import TestCase

from .models import Movie
from .recommender import build_movie_dataframe, get_content_based_recommendations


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
