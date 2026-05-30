import pandas as pd
from django.core.management.base import BaseCommand
from movies.models import Movie


class Command(BaseCommand):
    help = "Import movies from data/movies.csv"

    def handle(self, *args, **kwargs):
        file_path = "data/movies.csv"

        df = pd.read_csv(file_path)

        for _, row in df.iterrows():
            Movie.objects.get_or_create(
                title=row["title"],
                defaults={
                    "genre": row["genre"],
                    "release_year": row["release_year"],
                    "description": row["description"],
                }
            )

        self.stdout.write(
            self.style.SUCCESS("Movies imported successfully without duplicates!")
        )