from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("movies", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="movie",
            name="average_rating",
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="movie",
            name="imdb_id",
            field=models.CharField(blank=True, max_length=20),
        ),
        migrations.AddField(
            model_name="movie",
            name="ml_movie_id",
            field=models.IntegerField(blank=True, null=True, unique=True),
        ),
        migrations.AddField(
            model_name="movie",
            name="rating_count",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="movie",
            name="tmdb_id",
            field=models.CharField(blank=True, max_length=20),
        ),
    ]
