from django.db import models


class Movie(models.Model):
    ml_movie_id = models.IntegerField(null=True, blank=True, unique=True)
    title = models.CharField(max_length=200)
    genre = models.CharField(max_length=200)
    release_year = models.IntegerField()
    description = models.TextField()
    average_rating = models.FloatField(null=True, blank=True)
    rating_count = models.PositiveIntegerField(default=0)
    imdb_id = models.CharField(max_length=20, blank=True)
    tmdb_id = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.title
