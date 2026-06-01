import re
from pathlib import Path

import pandas as pd
from django.core.management.base import BaseCommand

from movies.models import Movie


class Command(BaseCommand):
    help = "Import movies and rating statistics from the MovieLens small dataset"

    def handle(self, *args, **kwargs):
        data_dir = Path("data/ml-latest-small")
        movies_path = data_dir / "movies.csv"
        ratings_path = data_dir / "ratings.csv"
        links_path = data_dir / "links.csv"

        movies_df = pd.read_csv(movies_path)
        ratings_df = pd.read_csv(ratings_path)
        links_df = pd.read_csv(links_path)

        rating_stats = (
            ratings_df
            .groupby("movieId")["rating"]
            .agg(average_rating="mean", rating_count="count")
            .reset_index()
        )

        df = movies_df.merge(rating_stats, on="movieId", how="left")
        df = df.merge(links_df, on="movieId", how="left")
        df["average_rating"] = df["average_rating"].fillna(0)
        df["rating_count"] = df["rating_count"].fillna(0).astype(int)
        df["release_year"] = df["title"].str.extract(r"\((\d{4})\)\s*$")
        df = df.dropna(subset=["release_year"])
        df["release_year"] = df["release_year"].astype(int)
        df["clean_title"] = df["title"].apply(self.clean_title)
        df["genre"] = df["genres"].str.replace("|", ", ", regex=False)
        df["description"] = df.apply(self.build_description, axis=1)
        df["imdb_id"] = df["imdbId"].fillna("").apply(self.clean_external_id)
        df["tmdb_id"] = df["tmdbId"].fillna("").apply(self.clean_external_id)

        created_count = 0
        updated_count = 0

        for _, row in df.iterrows():
            movie = Movie.objects.filter(ml_movie_id=row["movieId"]).first()

            if movie is None:
                movie = Movie.objects.filter(
                    title__iexact=row["clean_title"],
                    release_year=row["release_year"],
                    ml_movie_id__isnull=True,
                ).first()

            if movie is None:
                movie = Movie(ml_movie_id=row["movieId"])
                created_count += 1
            else:
                updated_count += 1

            movie.ml_movie_id = row["movieId"]
            movie.title = row["clean_title"]
            movie.genre = row["genre"]
            movie.release_year = row["release_year"]
            movie.description = row["description"]
            movie.average_rating = round(float(row["average_rating"]), 2)
            movie.rating_count = int(row["rating_count"])
            movie.imdb_id = row["imdb_id"]
            movie.tmdb_id = row["tmdb_id"]
            movie.save()

        self.stdout.write(
            self.style.SUCCESS(
                f"MovieLens import complete: {created_count} created, {updated_count} updated."
            )
        )

    @staticmethod
    def clean_title(title):
        return re.sub(r"\s*\(\d{4}\)\s*$", "", str(title)).strip()

    @staticmethod
    def clean_external_id(value):
        if pd.isna(value) or value == "":
            return ""
        return str(int(float(value)))

    @staticmethod
    def build_description(row):
        rating = round(float(row["average_rating"]), 2)
        return (
            f"MovieLens genres: {row['genre']}. "
            f"Average rating: {rating} from {int(row['rating_count'])} ratings."
        )
