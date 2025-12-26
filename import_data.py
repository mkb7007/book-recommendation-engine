import os
import pandas as pd
from db import get_connection, init_db

init_db()
conn = get_connection()

DATA_DIR = "data"
books_df = pd.read_csv(os.path.join(DATA_DIR, "books.csv"))
ratings_df = pd.read_csv(os.path.join(DATA_DIR, "ratings.csv"))
tags_df = pd.read_csv(os.path.join(DATA_DIR, "tags.csv"))
book_tags_df = pd.read_csv(os.path.join(DATA_DIR, "book_tags.csv"))

# Map tag_id → name
tag_map = dict(zip(tags_df.tag_id, tags_df.tag_name))

# Build genres field from top 3 tags per book
book_tags_grouped = book_tags_df.groupby(
    "goodreads_book_id").tag_id.apply(list).to_dict()


def get_genres(goodreads_id, topn=3):
    tags = book_tags_grouped.get(goodreads_id, [])
    names = [tag_map.get(t, "") for t in tags[:topn]]
    return ",".join([n for n in names if n])


# Insert books
for _, row in books_df.iterrows():
    conn.execute("""INSERT OR IGNORE INTO books 
                    (id, title, authors, genres, image_url, description) 
                    VALUES (?, ?, ?, ?, ?, ?)""",
                 (int(row['book_id']),
                  row['title'],
                  row['authors'],
                  get_genres(row['book_id']),
                  row.get('image_url', ''),
                  row.get('description', '')))
conn.commit()

# Insert ratings (optional, kept for DB completeness)
for _, row in ratings_df.iterrows():
    conn.execute("""INSERT OR IGNORE INTO ratings (user_id, book_id, rating) VALUES (?, ?, ?)""",
                 (int(row['user_id']), int(row['book_id']), float(row['rating'])))
conn.commit()

conn.close()
print("✅ Books (with genres) and Ratings imported!")
