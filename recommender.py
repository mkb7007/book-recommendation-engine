import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from db import get_connection


def build_similarity_matrix():
    conn = get_connection()
    books = pd.read_sql("SELECT * FROM books", conn)
    conn.close()

    # Fill NA genres with empty strings
    books['genres'] = books['genres'].fillna("")

    # Convert genres to bag-of-words
    count = CountVectorizer(tokenizer=lambda x: x.split(","))
    genre_matrix = count.fit_transform(books['genres'])

    # Compute cosine similarity
    cosine_sim = cosine_similarity(genre_matrix, genre_matrix)

    return books, cosine_sim

# Get similar books


def get_similar_books(book_id, top_n=10):
    books, cosine_sim = build_similarity_matrix()
    if book_id not in books['id'].values:
        return []

    idx = books[books['id'] == book_id].index[0]
    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[
        1:top_n+1]

    book_indices = [i[0] for i in sim_scores]
    return books.iloc[book_indices].to_dict(orient="records")
