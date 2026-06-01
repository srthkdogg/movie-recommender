import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .models import Movie


def build_movie_dataframe():
    """Convert Movie database rows into a pandas DataFrame for analysis."""
    movies = Movie.objects.values("id", "title", "genre", "release_year", "description")
    df = pd.DataFrame.from_records(movies)

    if df.empty:
        return df

    text_columns = ["title", "genre", "description"]
    df[text_columns] = df[text_columns].fillna("")
    df["release_year"] = df["release_year"].fillna("").astype(str)

    # Give genre extra weight because it is a strong signal for movie similarity.
    df["content"] = (
        df["title"]
        + " "
        + df["genre"]
        + " "
        + df["genre"]
        + " "
        + df["genre"]
        + " "
        + df["description"]
        + " "
        + df["release_year"]
    )

    return df


def get_content_based_recommendations(selected_movie, limit=5):
    """
    Recommend movies by comparing title, genre, year, and description text.

    TF-IDF turns movie text into numbers. Cosine similarity then measures
    which movie vectors point in a similar direction.
    """
    df = build_movie_dataframe()

    if df.empty or selected_movie.id not in set(df["id"]):
        return []

    vectorizer = TfidfVectorizer(stop_words="english")
    movie_vectors = vectorizer.fit_transform(df["content"])
    similarity_matrix = cosine_similarity(movie_vectors)

    selected_index = df.index[df["id"] == selected_movie.id][0]
    similarity_scores = list(enumerate(similarity_matrix[selected_index]))

    ranked_scores = sorted(similarity_scores, key=lambda item: item[1], reverse=True)
    ranked_scores = [
        (index, score)
        for index, score in ranked_scores
        if df.iloc[index]["id"] != selected_movie.id
        and score > 0
    ][:limit]

    movie_ids = [int(df.iloc[index]["id"]) for index, _ in ranked_scores]
    movies_by_id = Movie.objects.in_bulk(movie_ids)

    recommendations = []
    for index, score in ranked_scores:
        movie_id = int(df.iloc[index]["id"])
        movie = movies_by_id[movie_id]
        movie.similarity_score = round(float(score) * 100, 1)
        recommendations.append(movie)

    return recommendations
