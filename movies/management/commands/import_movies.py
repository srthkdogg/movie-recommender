import pandas as pd
from django.core.management.base import BaseCommand
from movies.models import Movie


class Command(BaseCommand):
    help = "Import movies from data/movies.csv"

    def handle(self, *args, **kwargs):
        file_path = "data/movies.csv"

        df = pd.read_csv(file_path)
        required_columns = ["title", "genre", "release_year", "description"]

        missing_columns = [column for column in required_columns if column not in df.columns]
        if missing_columns:
            self.stderr.write(
                self.style.ERROR(f"Missing required columns: {', '.join(missing_columns)}")
            )
            return

        df = df[required_columns].copy()
        df = df.dropna(subset=["title", "genre", "release_year"])
        df["title"] = df["title"].astype(str).str.strip()
        df["genre"] = df["genre"].astype(str).str.strip()
        df["description"] = df["description"].fillna("").astype(str).str.strip()
        df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce")
        df = df.dropna(subset=["release_year"])
        df["release_year"] = df["release_year"].astype(int)
        df = df.drop_duplicates(subset=["title", "release_year"])

        imported_count = 0
        for _, row in df.iterrows():
            _, created = Movie.objects.get_or_create(
                title=row["title"],
                release_year=row["release_year"],
                defaults={
                    "genre": row["genre"],
                    "description": row["description"],
                }
            )
            if created:
                imported_count += 1

        self.stdout.write(
            self.style.SUCCESS(f"Imported {imported_count} new movies from {len(df)} clean rows.")
        )
